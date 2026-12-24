"""Checks of the patch tool. Run: python3 tests/test_l8patch.py [DUMPFLASH.BIN]
Without a dump only the refusals are checked. With a matching dump also the result, in a temporary folder."""
import os,subprocess,sys,tempfile
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','l8patch.py'); n=0
def run(path,cmd='build',answer='at my own risk\n'):
    with tempfile.TemporaryDirectory() as d:
        r=subprocess.run([sys.executable,T,cmd,path,'--out',os.path.join(d,'out')],input=answer,capture_output=True,text=True)
        return r.returncode,r.stdout+r.stderr,sorted(os.path.relpath(os.path.join(a,f),d) for a,_,l in os.walk(d) for f in l)
def refused(data,text,**k):
    global n
    with tempfile.NamedTemporaryFile(delete=False) as f: f.write(data)
    try: c,o,l=run(f.name,**k)
    finally: os.unlink(f.name)
    assert c==1 and not l and text in o,(c,o,l); n+=1
SIZE=0x7f0000
def fake(main,boot=b'1.10'):
    b=bytearray(b'\xff'*SIZE)
    for o,v in ((0xbfffc,boot),(0x2bfffc,main),(0x2cfffc,b'1.00'),(0x7efffc,b'1.00')): b[o:o+4]=v
    return bytes(b)
refused(b'','exactly'); refused(b'\xff'*(SIZE-1),'exactly'); refused(b'\xff'*(SIZE+0x200000),'too large')
refused(b'ZOOM L8 SYSTEM'+bytes(100),'update file'); refused(fake(b'1.12',b'1.00'),'1.12'); refused(fake(b'1.30'),'content does not'); refused(fake(b'1.48'),'already runs'); refused(fake(b'1.50'),'already runs')
if len(sys.argv)>1:
    d=open(sys.argv[1],'rb').read(); c,o,l=run(sys.argv[1]); assert c==0 and l==[os.path.join('out','custom-1.50','L8MAIN.BIN'),os.path.join('out','original-1.30','L8MAIN.BIN')] and '88D0' in o and '1F21' in o,(c,o,l)
    c,o,l=run(sys.argv[1],answer='yes\n'); assert c==1 and not l; c,o,l=run(sys.argv[1],'check',''); assert c==0 and not l; n+=3
    for i in (0,0xbffff,0xc0000,0x150000,0x2bfff0,0x2c0010,0x500000,SIZE-1): x=bytearray(d); x[i]^=1; refused(bytes(x),'does not match')   # one flipped bit anywhere
print('ok,',n,'checks')
