import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from t3 import *
from ktest import sym,KS,AK,fb
import math
n=0; f=lambda x:fb(x); LG=20*math.log10(2)
def near(i,x): return abs(struct.unpack('<f',struct.pack('<I',i))[0]-x)<=1e-6*max(1,abs(x))
base={a:0 for a in range(KS,KS+0)}
R=[1.5,2,3,4,6,10,20,1000]; ms=lambda t:1-math.exp(-8/48000/(t/1000)); LIM=[2,51,8,25,16,16]; AT=[.5,1,1.5,2,3,4,5,7,10,15,20,30,40,60,80,100]; RL=[30,40,60,80,110,145,180,220,300,440,600,800,1000,1300,1600,2000]
for ch in range(8):
  for p in range(6):
    for v in range(128):
        s=go(m,[cmd(16,ch,p,v)]); n+=1; k={x&~3 for x in s.writes if not RING<=x<RING+0x30 and not 0xc0416694<=x<0xc0416714}
        g=lambda o:s.ld(KS+36*ch+o,4); b=KS+36*ch
        assert s.log==[] or all(l[0]!='post' for l in s.log)
        if v>=LIM[p]: assert not k,(ch,p,v,k); continue
        want={0:{b,AK,}|({AK+8} if v else set()),1:{b+4},2:{b+8},3:{b+12},4:{b+28},5:{b+32}}[p]
        assert k==want,(ch,p,v,[hex(x) for x in k])
        if p==0: assert g(0)==v and s.ld(AK,4)==1
        if p==1: assert near(g(4),-v/LG)
        if p==2: assert near(g(8),1-1/R[v])
        if p==3: assert near(g(12),v*.5/LG)
        if p==4: assert near(g(28),ms(AT[v]))
        if p==5: assert near(g(32),ms(RL[v]))
print('command 16:',n,'ok')
# protection: four blocks that take too long in quick succession switch everything off, nothing else does
an,aus=struct.unpack_from('<2I',raw,0xe003c+0xc0555ff8+16-0xc050c7e0)
def lauf(folge,aktiv=1,iv=496000):
    s=Sim({},{0xc050700c:lambda s,R:0,0x80008f20:lambda s,R:0}); s.tstep=lambda s:0; t=5000; s.st(AK,aktiv,4)
    for c in range(8): s.st(KS+36*c,1,4)
    s.tsc=t; s.call(an,{})
    for i,d in enumerate(folge):
        t+=iv; s.tsc=t&M; s.call(an,{}); s.tsc=(t+int(d*iv))&M; s.call(aus,{})
        if s.ld(AK+8,4): return i+1,[s.ld(KS+36*c,4) for c in range(8)]
    return None,[s.ld(KS+36*c,4) for c in range(8)]
A=[1]*8
assert lauf([.87]*600)==(None,A); assert lauf([.9]*3+[.6]*300)==(None,A); assert lauf([.88]*4)==(4,[0]*8); assert lauf([.95]*9,0)==(None,A)
assert lauf(([.9]+[.6]*299)*8)==(None,A); assert lauf(([.9]+[.6]*20)*8)[1]==[0]*8
print('protection ok')
