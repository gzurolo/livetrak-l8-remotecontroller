import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from t1 import *
from ktest import sym,KS,AK
import math,cmath
W0=0xc0416694; B14=0xc0583ea8; RATE=48000
FN=struct.unpack_from('<8I',raw,0xe003c+0xc0556434-0xc050c7e0)
g=lambda R,k:bf(R[k])
def fdiv(s,R): return fb(g(R,'a4')/g(R,'b4'))
MA={FN[0]:fdiv,FN[1]:lambda s,R:fb(math.cos(g(R,'a4'))),FN[2]:lambda s,R:fb(math.sin(g(R,'a4'))),FN[3]:lambda s,R:RATE,FN[4]:lambda s,R:fb(g(R,'a4')**g(R,'b4')),
 0xc050b920:None,0xc050b900:None}
MA={k:v for k,v in MA.items() if v}
SW={0xc05838fc+4*i+k:v>>8*k&255 for i,v in enumerate((0xc04d458c,0xc04d4554,0xc04d44ba,0xc04d4414,0xc04d44ba,0xc04d4414,0xc04d4390,0xc04d431a,0xc04d422e,0xc04d4156,0xc04d3fc0)) for k in range(4)}
def memcpy(s,R):
    for i in range(R['a6']): x=s.rb(R['b4']+i); s.st(R['a4']+i,x,1); s.writes[R['a4']+i]=x
CP={0xc04c3cb8:memcpy,0xc050a8a0:memcpy}
def fl(s,a,n): return [bf(s.ld(a+4*i,4)) for i in range(n)]
def H(c,f,fs=48000.):
    z=cmath.exp(-2j*math.pi*f/fs)
    if len(c)==5: return 20*math.log10(abs((c[0]+c[1]*z+c[2]*z*z)/(1-c[3]*z-c[4]*z*z)))
    return 20*math.log10(abs((c[0]+c[1]*z)/(1-c[2]*z)))
SET={'mid1':(0xc048c7c4,0x1181a138,40,5),'mid2':(0xc048c868,0x1181a138,40,5),'low1':(0xc048c904,0x1181a2c8,24,3),'low2':(0xc048c9a0,0x1181a2c8,24,3),'hi1':(0xc048ca4c,0x1181a048,24,3),'hi2':(0xc048caec,0x1181a048,24,3)}
def ko(name,slot,val,by={},hook=True):
    m=dict(SW)
    ch=slot-(slot>6)-(slot>8)
    for i,v in by.items():   # 8-11 Low Cut, Low, Mid, High in Hz, 12 Q
        o=48*ch+(17 if i==12 else 6+2*(i-8)); m[W0+o]=v&255
        if i<12: m[W0+o+1]=v>>8
    if not hook:
        for i in range(4): m[0xc05568c4+i]=0xc04d45cc>>8*i&255
    s=Sim(m,{**MA,**CP}); pc,b,st,n=SET[name]; s.call(pc,{'a4':slot,'b4':val,'a6':0}); 
    w={x for x in s.writes if 0x11810000<=x<0x11820000}; assert w=={b+st*slot+i for i in range(4*n)},(name,slot,[hex(x) for x in sorted(w)][:4]+[hex(b+st*slot)])
    return fl(s,b+st*slot,n)
if __name__=='__main__':
    # 1) Does Zoom's filter calculation run correctly in the simulator? Low cut 75 Hz against Zoom's fixed table
    global_=0
    for i,rt in enumerate((44100,48000)):
        RATE=rt; s=Sim(dict(SW),{**MA}); T=0xc0600000
        s.call(0xc04d45cc,{'a4':T,'b4':fb(75.0),'a6':0,'b6':0,'b8':3,'a8':0x3f34fdf4}); z=Sim({},{}); z.call(0xc048c344,{'a4':0,'b4':i}); print(rt,fl(s,T,5),fl(z,0x11819cf8,5))
    RATE=48000

    FR=[20*2**((k-1)/12) for k in range(1,121)]
    k=0
    for name in SET:      # default values: exactly like the original; other channels stay untouched
        for slot in range(10):
            for v in (0,17,30,45,60):
                a=ko(name,slot,v,{},False); assert a==ko(name,slot,v),(name,slot,v,a,ko(name,slot,v)); k+=1
                ch=slot-(slot>6)-(slot>8); s=None
                assert a==ko(name,slot,v,{8:0,9:19,10:20480,11:1,12:81}),(name,v)   # invalid values = default
    print('default unchanged',k)
    for name,by,val,fr in (('mid2',{},60,(500,2500,8000)),('mid2',{10:640},60,(320,640,1280)),('mid2',{10:640,12:41},60,(320,640,1280)),('mid1',{10:2560,12:61},0,(1280,2560,5120)),('low2',{},60,(20,50,100,200,1000)),('low2',{9:200},60,(40,100,201,400,2000)),('hi2',{},60,(1000,5000,10000,20000)),('hi2',{11:2560},60,(1000,2560,5000,10000))):
        c=ko(name,8,val,by); print(name,by,val,[(f,round(H(c,f),1)) for f in fr],[round(x,4) for x in c])
