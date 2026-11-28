"""SmartBench Pro Rev G host utility. No automatic arm, no bench claims."""
import argparse, struct, zlib, csv, pathlib, threading, time, math, json, statistics

def decode(payload,n,rate,event,crc,vref=3.3):
    if not (0<n<=90000 and n%3==0 and rate>0 and 0<=event<n and math.isfinite(vref) and 0<vref<=3.6):
        raise ValueError('Invalid frame metadata')
    if len(payload)!=2*n or zlib.crc32(payload)!=crc: raise ValueError('Length or CRC mismatch')
    a=struct.unpack('<'+'H'*n,payload)
    for k in range(0,n,3):
        r=a[k:k+3];v=[(x&0xfff)*vref/4096 for x in r]
        yield ((k-event)/rate,(v[0]-.5)/2.5,2*v[1],2*v[2],bool(any(x&0x8000 for x in r)),bool(any((x&0xfff) in (0,4095) for x in r)))

def save(path, rows):
    with open(path,'w',newline='') as f:
        w=csv.writer(f);w.writerow(['t_current_s','current_A_nominal','vin_V_nominal','load_V_nominal','ADC_error','ADC_clipped']);w.writerows(rows)

def summary(rows):
    """Nominal waveform metrics; no interpolation for sequentially sampled voltage/current."""
    if not rows: raise ValueError('Empty capture')
    post=[r for r in rows if r[0]>=0]
    if not post: raise ValueError('Missing post-event data')
    if any(r[4] or r[5] for r in rows):return {'valid':False,'reason':'ADC error or clipping; metrics withheld'}
    steady=post[-max(1,len(post)//10):]
    return {'valid':True,'peak_A_nominal':max(r[1] for r in post),'min_vin_V_nominal':min(r[2] for r in post),'min_load_V_nominal':min(r[3] for r in post),'steady_A_nominal':statistics.fmean(r[1] for r in steady),'duration_s':rows[-1][0]-rows[0][0],'warning':'Uncalibrated, bandwidth-limited, sequential ADC data'}

class Session:
    def __init__(self,port):
        import serial
        self.s=serial.Serial(port,115200,timeout=.25,write_timeout=.5)
        self.lock=threading.Lock();self.stop=threading.Event();self.worker=None
    def __enter__(self):
        self.worker=threading.Thread(target=self._heartbeat,daemon=True);self.worker.start();return self
    def __exit__(self,*exc):
        self.stop.set()
        if self.worker:self.worker.join(timeout=2)
        try:self.command('DISARM',quiet=True)
        except Exception:pass
        self.s.close()
    def _heartbeat(self):
        while not self.stop.wait(.3):
            try:self.command('PING',quiet=True)
            except Exception:
                self.stop.set();return # device host-loss timeout will disarm
    def command(self,cmd,out='capture.csv',vref=3.3,quiet=False):
        with self.lock:
            self.s.write((cmd+'\n').encode('ascii'))
            deadline=time.monotonic()+2
            while time.monotonic()<deadline:
                line=self.s.readline().decode('ascii',errors='replace').strip()
                if not line:continue
                if line.startswith('WAVE,'):
                    _,n,rate,event,err,crc=line.split(',');n,rate,event,err=int(n),int(rate),int(event),int(err)
                    if not (0<n<=90000 and n%3==0):raise ValueError('Unsafe packet length')
                    buf=bytearray();end=time.monotonic()+8
                    while len(buf)<n*2 and time.monotonic()<end:buf.extend(self.s.read(n*2-len(buf)))
                    rows=list(decode(bytes(buf),n,rate,event,int(crc,16),vref));save(out,rows)
                    report=summary(rows) if not err else {'valid':False,'reason':'Firmware capture error or missing trigger'}
                    pathlib.Path(out).with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n');print(report);return line
                if line.startswith(('OK','ERR','STATUS')):
                    if not quiet:print(line)
                    return line
                if not quiet:print(line)
            raise TimeoutError('No device reply')

def selftest(session, out="selftest.json"):
    """After explicit manual ARM in TEST mode, exercise all four internal loads.
    Engineering screening only; reference resistors are not traceable standards.
    """
    rows=[]
    try:
        for state in (0,1,2,3,0):
            if session.command(f'LOAD {state}',quiet=True)!='OK LOAD':raise RuntimeError('Reference load rejected; ensure TEST mode and explicit arm')
            time.sleep(.2)
            line=session.command('STATUS',quiet=True)
            fields=line.split(',')
            if len(fields)!=12 or fields[0]!='STATUS':raise RuntimeError('Invalid status')
            armed,fault,valid=map(int,fields[1:4]);amps,vin,vdut,vref,t1,t2,charge,energy=map(float,fields[4:])
            if not armed or fault or not valid or not all(map(math.isfinite,(amps,vin,vdut,vref,t1,t2))) or not 4.5<=vin<=5.5 or t1>=70 or t2>=70:raise RuntimeError('Unsafe or invalid status; self-test stopped')
            # The 10k bleed and 40k voltage divider present an approximately 0.625 mA load at 5 V.
            expected=vref*((1/100 if state&1 else 0)+(1/22 if state&2 else 0)+1/10000+1/40000)
            tol=.03*abs(expected)+.001
            rows.append({'state':state,'current_A_nominal':amps,'input_V_nominal':vin,'reference_V_nominal':vref,'expected_A_nominal':expected,'screening_limit_A':tol,'screening_pass':abs(amps-expected)<=tol,'temperature_C':[t1,t2]})
            if not rows[-1]['screening_pass']:break
    finally:
        session.command('DISARM',quiet=True)
    report={'complete':len(rows)==5,'screening_pass':len(rows)==5 and all(x['screening_pass'] for x in rows),'results':rows,'limitations':'Nominal resistor values, uncalibrated sensors, provisional ±3% + 1 mA screening only; not traceable calibration.'}
    if len(rows)>=3:
        a,b=rows[1],rows[2];di=b['current_A_nominal']-a['current_A_nominal']
        if abs(di)>.1:report['path_resistance_ohm_nominal']=((b['input_V_nominal']-b['reference_V_nominal'])-(a['input_V_nominal']-a['reference_V_nominal']))/di
    pathlib.Path(out).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2));return report

def main():
    p=argparse.ArgumentParser();p.add_argument('port');p.add_argument('--out',default='capture.csv');p.add_argument('--vref',type=float,default=3.3);a=p.parse_args()
    print('Manual commands: PING STATUS CLEAR ACK ARM DISARM CAP_ARM LOAD 0..3 CAP_LOAD 0..3 GET SELFTEST QUIT')
    print('Start disarmed. Open physical ARM, CLEAR if faulted, close ARM, ACK, then ARM or CAP_ARM within 5 s. No automatic re-arm.')
    with Session(a.port) as s:
        while not s.stop.is_set():
            cmd=input('smartbench> ').strip().upper()
            if cmd=='QUIT':break
            if cmd=='SELFTEST':
                selftest(s,str(pathlib.Path(a.out).with_name('selftest.json')));continue
            if cmd not in ('PING','STATUS','CLEAR','ACK','ARM','DISARM','CAP_ARM','GET') and cmd not in {f'{c} {n}' for c in ('LOAD','CAP_LOAD') for n in range(4)}:
                print('Unknown command');continue
            s.command(cmd,a.out,a.vref)
if __name__=='__main__':main()
