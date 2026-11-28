import unittest, struct,zlib
from smartbench import decode
class Test(unittest.TestCase):
 def test_sample(self):
  b=struct.pack('<HHH',621,3103,3103);r=list(decode(b,3,300000,0,zlib.crc32(b)))[0];self.assertAlmostEqual(r[1],0,delta=.001);self.assertAlmostEqual(r[2],5,delta=.01)
 def test_crc(self):
  with self.assertRaises(ValueError):list(decode(b'\0'*6,3,300000,0,1))
 def test_error(self):
  b=struct.pack('<HHH',0x8000,1,4095);r=list(decode(b,3,300000,0,zlib.crc32(b)))[0];self.assertTrue(r[4]);self.assertTrue(r[5])

class Extra(unittest.TestCase):
 def test_invalid_metadata(self):
  for n,rate,event in [(0,1,0),(3,0,0),(3,1,3),(90003,1,0)]:
   with self.assertRaises(ValueError):list(decode(b'',n,rate,event,0))
 def test_summary(self):
  from smartbench import summary
  self.assertFalse(summary([(0,.1,5,5,False,True)])['valid'])
  self.assertEqual(summary([(0,.1,5,4.9,False,False),(.1,.2,5,4.8,False,False)])['peak_A_nominal'],.2)

class SelfTest(unittest.TestCase):
 def test_selftest_and_disarm(self):
  import tempfile,pathlib
  from unittest.mock import patch
  from smartbench import selftest
  class Fake:
   def __init__(self): self.commands=[];self.n=0
   def command(self,cmd,quiet=True):
    self.commands.append(cmd)
    if cmd.startswith('LOAD '):self.n=int(cmd[-1]);return 'OK LOAD'
    if cmd=='DISARM':return 'OK DISARM'
    i=5*((1/100 if self.n&1 else 0)+(1/22 if self.n&2 else 0)+1/10000+1/40000)
    return f'STATUS,1,0,1,{i},5,0,5,25,25,0,0'
  f=Fake()
  with tempfile.TemporaryDirectory() as tmp, patch('smartbench.time.sleep'),patch('builtins.print'):
   result=selftest(f,str(pathlib.Path(tmp)/'selftest.json'))
  self.assertTrue(result['screening_pass']);self.assertEqual(f.commands[-1],'DISARM');self.assertNotIn('ARM',f.commands)
 def test_selftest_fail_closed(self):
  from smartbench import selftest
  class Fake:
   def __init__(self): self.commands=[]
   def command(self,cmd,quiet=True):self.commands.append(cmd);return 'ERR'
  f=Fake()
  with self.assertRaises(RuntimeError):selftest(f)
  self.assertEqual(f.commands[-1],'DISARM')

if __name__=='__main__':unittest.main()
