"""Free EQ points: audio processing bit-exact against a Python calculation, also with random interrupts."""
from sim import *
import random,math
from ktest import sym,KS,AK,BUF,SV
PR,PS=sym['prec'],sym['pstate']; f=f32
COEF=[[1.0609744787216187,-1.8614084720611572,0.816495954990387,-0.8774704933166504],[1.005037784576416,-1.9977778196334839,0.9927828311920166,-0.9978206753730774],[0.28022485971450806,0.21571718156337738,-0.031136101111769676,0.750911295413971],[1.0,-1.9998623132705688,0.999869167804718,-0.999869167804718]]
class PRef:
    def __init__(s): s.an=[0]*8; s.ra=[0]*8; s.cur=[[0.]*12 for _ in range(8)]; s.z=[[0.]*12 for _ in range(8)]; s.st=[[0.]*7 for _ in range(10)]; s.ak=0
    def block(s,b):
        s.ak=0
        for c in range(8):
            if not s.an[c]: continue
            s.ak=1; sl=[c] if c<6 else [2*c-6,2*c-5]
            if s.ra[c]:
                k=1/16 if s.ra[c]>512 else 1.; s.ra[c]-=1
                s.cur[c]=[f(x+f(f(y-x)*k)) for x,y in zip(s.cur[c],s.z[c])]
            elif s.an[c]==3: s.an[c]=0; continue
            C=s.cur[c]
            for q in sl:
                x1,p1,w1,q1,w2,r1,w3=s.st[q]
                p2=p1
                def bell(c,x,x1,y1,w): y=f(f(f(c[0]*x)+w)+f(c[1]*f(x1-y1))); return y,f(f(c[2]*x1)+f(c[3]*y1))
                for i in range(64):
                    x=b[q][i]; p,w1=bell(C[0:4],x,x1,p1,w1); u,w2=bell(C[4:8],p,p1,q1,w2); r,w3=bell(C[8:12],u,q1,r1,w3); x1,p1,q1,r1=x,p,u,r; b[q][i]=r
                s.st[q]=[x1,p1,w1,q1,w2,r1,w3]
if __name__=='__main__':
    r=random.Random(3); ref=PRef(); s=Sim({},{}); mx=0; n=0
    def wr(b):
        for q in range(10):
            for i,x in enumerate(b[q]): s.st(BUF+256*q+4*i,fb(x),4)
    def lauf(b):
        global mx,n
        b=[[f(x) for x in q] for q in b]; wr(b); s.writes={}; s.exits=(0x80005480,)
        regs={x+str(i):r.getrandbits(32) for x in 'ab' for i in range(32)}; regs.update(a10=0x11811208,b15=0xc0700000,b9=256*r.randrange(10))
        s.call(sym['komp'],regs)
        for k,v in regs.items():
            if k not in('a0','b2','b4','b31'): assert s.R[k]==v,(k,hex(s.R[k]),hex(v))
        ok=[(BUF,BUF+2560),(AK,AK+4),(KS,KS+288),(SV,SV+256),(PR,PR+832),(PS,PS+320)]
        assert all(any(a<=x<z for a,z in ok) for x in s.writes),[hex(x) for x in s.writes if not any(a<=x<z for a,z in ok)][:4]
        ref.block(b); g=[[s.ld(BUF+256*q+4*i,4) for i in range(64)] for q in range(10)]; n+=1; mx=max(mx,s.cyc)
        for q in range(10):
            for i in range(64): assert g[q][i]==fb(b[q][i]),(n,q,i,bf(g[q][i]),b[q][i])
        for c in range(8): assert s.ld(PR+104*c,4)==ref.an[c] and s.ld(PR+104*c+4,4)==ref.ra[c],(n,c)
        assert s.ld(AK,4)==ref.ak
        return s.cyc
    def setz(c,an,ra,cur,z):
        ref.an[c]=an; ref.ra[c]=ra; ref.cur[c]=[f(x) for x in cur]; ref.z[c]=[f(x) for x in z]; a=PR+104*c
        s.st(a,an,4); s.st(a+4,ra,4); s.st(AK,1,4)
        for i in range(12): s.st(a+8+4*i,fb(cur[i]),4); s.st(a+56+4*i,fb(z[i]),4)
        for q in ([c] if c<6 else [2*c-6,2*c-5]):
            ref.st[q]=[0.]*7
            for i in range(8): s.st(PS+32*q+4*i,0,4)
    ran=lambda:[[r.uniform(-1,1) for _ in range(64)] for _ in range(10)]; co=lambda:sum((r.choice(COEF) for _ in range(3)),[])
    print('everything off',lauf(ran()))
    for c in range(8):
        for d in range(8): setz(d,0,0,co(),co())
        setz(c,1,0,co(),co()); t=[lauf(ran()) for _ in range(3)][-1]
        if c in(0,7): print('only channel',c+1,'cycles',t)
    for irq in (None,lambda:r.random()<.02,lambda:r.random()<.3,lambda:True):
        s.irq=irq
        for c in range(8): setz(c,1,r.choice((0,1000,515)),co(),co())
        for _ in range(6): t=lauf(ran())
        if irq is None: print('all eight channels, 24 points: cycles',t,'= %.2f %% load'%(t/4960))
    # switching off: runs out to 0 dB, afterwards unchanged and without load
    N=COEF[3]*3; s.irq=None
    for c in range(8): setz(c,0,0,co(),co())
    setz(2,3,4,N,N); setz(6,3,2,N,N); lauf(ran())
    for _ in range(6): b=ran(); lauf(b)
    assert not any(ref.an) and not ref.ak; print('blocks',n,'bit-exact, maximum',mx)
