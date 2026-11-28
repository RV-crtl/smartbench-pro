// SmartBench Pro Rev G reference firmware — requires SDK build + bench qualification.
#include <cstdio>
#include <cstring>
#include <cmath>
#include <cstdint>
#include <algorithm>
#include <initializer_list>
#include "safety.hpp"
#include "pico/stdlib.h"
#include "hardware/i2c.h"
#include "hardware/adc.h"
#include "hardware/dma.h"
#include "hardware/watchdog.h"
#include "hardware/regs/adc.h"
constexpr unsigned LA=6,LB=7,WD=8,SET=9,TEST=10,DUT=11,FAULT=12,ARM=13,RUN=14,EN=15,WIN=16,STATUS=18,ERR=19,WOK=21,LATCH=22;
constexpr uint32_t N=90000, RATE=300000, PRE=15000;
static uint16_t samples[N];
static int dma_ch; static bool armed=false, fault=false, capturing=false, captured=false, pending=false;
static uint64_t last_host=0,last_poll=0,last_wd=0,cap_start=0; static RearmPolicy rearm;
static uint32_t event_index=0; static bool capture_error=false; static uint8_t load_state=0, next_load=0;
static float amps=0,vin=0,vref=0,vdut=0,t1=0,t2=0;
static uint64_t temp_at[2]={0,0}; static bool sensor_ok=false; static uint64_t sample_at=0;
static double charge=0,energy=0; static float last_i=0,last_p=0; static uint64_t integrate_at=0;
bool readreg(uint8_t a,uint8_t r,unsigned n,uint32_t &v){uint8_t b[3];if(i2c_write_timeout_us(i2c0,a,&r,1,true,1200)!=1)return false;if(i2c_read_timeout_us(i2c0,a,b,n,false,1200)!=int(n))return false;v=0;for(unsigned i=0;i<n;i++)v=(v<<8)|b[i];return true;}
bool wr16(uint8_t a,uint8_t r,uint16_t v){uint8_t b[]={r,uint8_t(v>>8),uint8_t(v)};return i2c_write_timeout_us(i2c0,a,b,3,false,1200)==3;}
bool bus(uint8_t a,float &v){uint32_t x;if(!readreg(a,5,3,x))return false;v=(x>>4)*0.0001953125f;return true;}
bool temp(uint8_t a,float &v){uint32_t x;unsigned k=a==0x48?0:1;if(!readreg(a,1,2,x))return false;if(x&0x2000){if(!readreg(a,0,2,x))return false;v=int16_t(x)*0.0078125f;temp_at[k]=time_us_64();}return temp_at[k]&&time_us_64()-temp_at[k]<350000;}
bool ready(uint8_t a){uint32_t x;return readreg(a,0x0b,2,x)&&(x&2);}
bool trigger_precision(){return wr16(0x40,1,0x3901)&&wr16(0x41,1,0x1801)&&wr16(0x44,1,0x1801);}
bool configure_sensors(){
 uint32_t m,d;temp_at[0]=temp_at[1]=0;
 for(uint8_t a:{0x40,0x41,0x44}){
  if(!readreg(a,0x3e,2,m)||m!=0x5449||!readreg(a,0x3f,2,d)||(d&0xfff0)!=0x2280)return false;
  if(!wr16(a,0,a==0x40?0x0010:0))return false;
 }
 for(uint8_t a:{0x48,0x49}){if(!readreg(a,0x0f,2,d)||(d&0x0fff)!=0x0117||!wr16(a,1,0x0080))return false;}
 if(!trigger_precision())return false;
 sleep_ms(150);return true; // only disarmed; wait for first conversions
}
bool poll(){
 uint32_t x,id;bool good=ready(0x40)&&ready(0x41)&&ready(0x44)&&readreg(0x40,0,2,id)&&(id&0x10)&&readreg(0x40,4,3,x);
 if(good){int32_t d=x>>4;if(d&0x80000)d-=0x100000;amps=d*78.125e-9f/.025f;good=bus(0x40,vref)&&bus(0x41,vin)&&bus(0x44,vdut)&&temp(0x48,t1)&&temp(0x49,t2)&&std::isfinite(amps)&&t1>=-20&&t2>=-20&&t1<70&&t2<70;}
 const bool started=trigger_precision();return good&&started;
}
bool mode_valid(){return gpio_get(TEST)!=gpio_get(DUT);} bool test_mode(){return !gpio_get(TEST)&&gpio_get(DUT);} 
bool permission(){return sensor_ok&&time_us_64()-sample_at<100000&&mode_valid()&&gpio_get(ARM)&&gpio_get(WIN)&&gpio_get(FAULT)&&gpio_get(WOK)&&vin>=4.5f&&vin<=5.5f;}
void set_load(uint8_t n){load_state=(armed&&test_mode())?n:0;gpio_put(LA,load_state&1);gpio_put(LB,load_state&2);}
void off(bool bad){if(capturing&&pending)capture_error=true;set_load(0);gpio_put(RUN,0);gpio_put(SET,0);armed=false;pending=false;integrate_at=0;rearm.invalidate();if(bad)fault=true;}
void begin_capture(){if(capturing||captured)return;adc_run(false);adc_fifo_drain();adc_select_input(0);adc_set_round_robin(7);adc_set_clkdiv(159.f);adc_fifo_setup(true,true,1,false,true);adc_hw->fcs |= ADC_FCS_OVER_BITS|ADC_FCS_UNDER_BITS;dma_channel_config c=dma_channel_get_default_config(dma_ch);channel_config_set_transfer_data_size(&c,DMA_SIZE_16);channel_config_set_read_increment(&c,false);channel_config_set_write_increment(&c,true);channel_config_set_dreq(&c,DREQ_ADC);dma_channel_configure(dma_ch,&c,samples,&adc_hw->fifo,N,true);cap_start=time_us_64();event_index=0;capture_error=false;capturing=true;adc_run(true);}
uint32_t cap_position(){return N-dma_channel_hw_addr(dma_ch)->transfer_count;}
uint32_t crc32(const uint8_t *p,size_t n){uint32_t c=~0u;while(n--){c^=*p++;for(int b=0;b<8;b++)c=(c>>1)^(0xedb88320u&-(c&1));}return ~c;}
void arm_now(){if(fault||gpio_get(EN)||gpio_get(LATCH)||!rearm.consume(gpio_get(ARM),permission(),time_us_64())){off(true);return;}gpio_put(RUN,1);sleep_us(20);gpio_put(SET,1);sleep_us(20);gpio_put(SET,0);armed=gpio_get(EN)&&gpio_get(LATCH);rearm.invalidate();charge=energy=0;integrate_at=0;if(!armed)off(true);}
void command(const char *s){last_host=time_us_64();if(!strcmp(s,"PING")){puts("OK PING");return;}if(!strcmp(s,"DISARM")){off(false);puts("OK DISARM");return;}if(!strcmp(s,"STATUS")){printf("STATUS,%d,%d,%d,%.7f,%.6f,%.6f,%.6f,%.3f,%.3f,%.8f,%.8f\n",armed,fault,sensor_ok,amps,vin,vdut,vref,t1,t2,charge,energy);return;}
 if(!strcmp(s,"CLEAR")){if(!armed&&!gpio_get(ARM)&&!capturing){fault=false;rearm.invalidate();rearm.observe(false);puts("OK CLEAR; close ARM then issue ACK");}else puts("ERR open ARM first");return;}
 if(!strcmp(s,"ACK")){puts(rearm.acknowledge(gpio_get(ARM),!fault&&permission(),!armed&&!capturing,time_us_64())?"OK ACK":"ERR ACK; open ARM then close and retry when healthy");return;}
 if(!strcmp(s,"ARM")){if(!capturing&&!captured&&!armed){arm_now();puts(armed?"OK ARM":"ERR ARM");}else puts("ERR BUSY");return;}
 if(!strcmp(s,"CAP_ARM")){if(!armed&&!fault&&rearm.token&&permission()&&!capturing&&!captured){begin_capture();pending=true;next_load=255;puts("OK CAP_ARM");}else puts("ERR CAP_ARM");return;}
 if(!strncmp(s,"LOAD ",5)&&strlen(s)==6&&s[5]>='0'&&s[5]<='3'){if(armed&&test_mode()&&!capturing){set_load(s[5]-'0');puts("OK LOAD");}else puts("ERR LOAD");return;}
 if(!strncmp(s,"CAP_LOAD ",9)&&strlen(s)==10&&s[9]>='0'&&s[9]<='3'){if(armed&&test_mode()&&!capturing&&!captured){begin_capture();pending=true;next_load=s[9]-'0';puts("OK CAP_LOAD");}else puts("ERR CAP_LOAD");return;}
 if(!strcmp(s,"GET")){if(captured&&!armed&&!capturing){printf("WAVE,%lu,%lu,%lu,%d,%08lx\n",(unsigned long)N,(unsigned long)RATE,(unsigned long)event_index,capture_error,(unsigned long)crc32(reinterpret_cast<const uint8_t*>(samples),sizeof(samples)));for(uint16_t v:samples){putchar_raw(v&255);putchar_raw(v>>8);watchdog_update();}stdio_flush();captured=false;puts("\nEND");}else puts("ERR NO_CAPTURE");return;}off(true);puts("ERR COMMAND");}
int main(){for(unsigned p:{LA,LB,WD,SET,RUN,STATUS,ERR}){gpio_init(p);gpio_put(p,0);gpio_set_dir(p,GPIO_OUT);}for(unsigned p:{TEST,DUT,FAULT,ARM,EN,WIN,WOK,LATCH}){gpio_init(p);gpio_set_dir(p,GPIO_IN);}stdio_init_all();i2c_init(i2c0,100000);gpio_set_function(4,GPIO_FUNC_I2C);gpio_set_function(5,GPIO_FUNC_I2C);adc_init();for(unsigned p:{26u,27u,28u})adc_gpio_init(p);dma_ch=dma_claim_unused_channel(true);watchdog_enable(500,true);bool configured=configure_sensors();char line[80];size_t len=0;
 while(true){uint64_t now=time_us_64();if(now-last_poll>=20000){last_poll=now;if(!configured&&!armed&&!capturing)configured=configure_sensors();sensor_ok=configured&&poll();if(!sensor_ok&&!armed&&!capturing)configured=false;if(sensor_ok){sample_at=time_us_64();float p=amps*(test_mode()?vref:vdut);if(armed&&integrate_at){double dt=(sample_at-integrate_at)*1e-6;charge+=(last_i+amps)*.5*dt;energy+=(last_p+p)*.5*dt;}integrate_at=armed?sample_at:0;last_i=amps;last_p=p;}}
  now=time_us_64();
  if(armed&&(!permission()||!gpio_get(EN)||!gpio_get(LATCH)||now-last_host>1500000||amps>.37f)){if(capturing){if(!event_index)event_index=cap_position();capture_error=true;}off(true);}rearm.observe(gpio_get(ARM));
  if(now-last_wd>=40000&&sensor_ok&&time_us_64()-sample_at<100000){last_wd=now;gpio_put(WD,1);sleep_us(2);gpio_put(WD,0);}watchdog_update();
  if(capturing){if(pending&&(!permission()||now-last_host>1500000)){capture_error=true;off(true);}if(pending&&cap_position()>=PRE){event_index=cap_position();pending=false;if(next_load==255){arm_now();if(!armed)capture_error=true;}else set_load(next_load);}if(!dma_channel_is_busy(dma_ch)){adc_run(false);capture_error=capture_error||event_index==0||(adc_hw->fcs&(ADC_FCS_OVER_BITS|ADC_FCS_UNDER_BITS))!=0;capturing=false;captured=true;off(false);puts("CAPTURE_READY");}}
  for(int k=0;k<32;k++){int c=getchar_timeout_us(0);if(c==PICO_ERROR_TIMEOUT)break;if(c=='\r')continue;if(c=='\n'){line[len]=0;command(line);len=0;}else if(c>=32&&c<127&&len<sizeof(line)-1)line[len++]=char(c);else{len=0;off(true);}}gpio_put(STATUS,armed);gpio_put(ERR,fault);tight_loop_contents();}
}
