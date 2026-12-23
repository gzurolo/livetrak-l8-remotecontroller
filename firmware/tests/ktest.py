from sim import *
import random,math
KD=0xc04b1b80; KS=KD+40+16; AK=KD+40; BUF=0x11811228; SV=0xc04b7800
sym=dict((l.split()[-1],int(l.split()[0],16)) for l in subprocess.run([OBJDUMP,'-t','h.elf'],capture_output=True,text=True).stdout.split('\n') if re.match('[0-9a-f]{8} ',l))
assert sym['kstand']==KS and sym['kaktiv']==AK,(hex(sym['kstand']),hex(sym['kaktiv']))
K=struct.unpack_from('<10f',raw,0x10990+KD-0xc043d140)
class Ref:   # the same calculation in Python, exact to 32 bits
    def __init__(s): s.st=[list(struct.unpack_from('<I8f',raw,0x10990+KS+36*c-0xc043d140)) for c in range(8)]; s.ak=0; s.kn=[(0.5,0.5)]*8
    def block(s,b):
        a=0
        if not s.ak: return
        for c in range(8):
            on,T,S,mkT,R,mk,g0,at,re_=s.st[c]
            if not on: S=mkT=0.; re_=f32(1-math.exp(-1/6/120))
            if not(on or R>K[9] or mk>K[9]): s.st[c][4:7]=[0.,0.,1.0]; continue
            a=1; sl=[c] if c<6 else [2*c-6,2*c-5]
            H,KK=s.kn[c]
            for t in range(8):
                p=0
                for q in sl: p=max([p]+[struct.unpack('<I',struct.pack('<f',abs(x)))[0] for x in b[q][8*t:8*t+8]])
                f=f32
                m=f(f(float(p&0x7fffff))*K[0]); e=float((p>>23)-127); x=f(f(K[2]-m)*f(m*K[1])); ov=f(f(f(e+m)+x)-T)
                h=f(ov+H); z=f(ov*S)
                if ov<H: z=f(f(f(h*h)*S)*KK)
                if h<0: z=0.
                if z>K[8]: z=K[8]
                R=f(R+f(f(z-R)*(at if z>R else re_))); mk=f(mk+f(f(mkT-mk)*re_))
                y=f(f(mk-R)+K[6]); n=int(y); u=f(y-n); w=f(f(f(f(u*K[5])+K[4])*u)+K[2]); g=bf(fb(w)+((n-16)<<23))
                d=f(f(g-g0)*K[7]); d2=f(d+d); d4=f(d2+d2); h1=f(g0+d); h2=f(g0+d2); h3=f(h1+d2); h4=f(h2+d2); G=[h1,h2,h3,h4,f(h1+d4),f(h2+d4),f(h3+d4),f(h4+d4)]; g0=g
                for q in sl:
                    for i in range(8): b[q][8*t+i]=f(b[q][8*t+i]*G[i])
            s.st[c][4:7]=[R,mk,g0]
        s.ak=a
def rund(x): return f32(x)
if __name__=='__main__':
    r=random.Random(4); ref=Ref(); mem={}; s=Sim(mem,{}); mx=0; n=0
    def wr(b):
        for q in range(10):
            for i,x in enumerate(b[q]): s.st(BUF+256*q+4*i,fb(x),4)
    def rdb(): return [[bf(s.ld(BUF+256*q+4*i,4)) for i in range(64)] for q in range(10)]
    def lauf(b):
        global mx
        wr(b); s.writes={}; s.exits=(0x80005480,)
        # sim calls with random registers; all but the freely usable ones must stay the same
        regs={x+str(i):r.getrandbits(32) for x in 'ab' for i in range(32)}; regs.update(a10=0x11811208,b15=0xc0700000,b9=256*r.randrange(10)); s.steps=0
        s.call(sym['komp'],regs)
        e=dict(regs); e['b4']=regs['a9']; e['b31']=(regs['b9']+regs['a10'])&M
        for k,v in e.items():
            if k not in('a0','b2','b4','b31') : assert s.R[k]==v,(k,hex(s.R[k]),hex(v))
        assert s.R['b4']==e['b4'] and s.R['b31']==e['b31']
        ok=[(BUF,BUF+2560),(AK,AK+4),(KS,KS+288),(SV,SV+256)]
        assert all(any(a<=x<z for a,z in ok) for x in s.writes),[hex(x) for x in s.writes if not any(a<=x<z for a,z in ok)][:4]
        return s.cyc
    # everything off
    b=[[f32(r.uniform(-1,1)) for _ in range(64)] for _ in range(10)]; c0=lauf(b); assert rdb()==b and not s.writes; print('all off: cycles',c0)
    def setz(c,**k):
        N=dict(on=0,T=1,S=2,mk=3,at=7,re=8)
        for a,v in k.items():
            ref.st[c][N[a]]=v if a=='on' else f32(v); s.st(KS+36*c+4*N[a],v if a=='on' else fb(v),4)
        ref.ak=1; s.st(AK,1,4)
    def vgl(b):
        global n,mx
        b=[[f32(x) for x in q] for q in b]; rb=[list(q) for q in b]; cy=lauf(b); ref.block(rb); g=rdb(); n+=1
        for q in range(10):
            for i in range(64):
                assert fb(g[q][i])==fb(rb[q][i]),(n,q,i,g[q][i],rb[q][i])
        for c in range(8):
            for j in range(4,7): assert s.ld(KS+36*c+4*j,4)==fb(ref.st[c][j]),(n,c,j)
        assert s.ld(AK,4)==ref.ak; mx=max(mx,cy); return cy
    for c in range(8): setz(c,on=1)
    ca=vgl(b); print('all eight on: cycles',ca)
    for k in range(60):
        if k%4==0:
            c=r.randrange(8); setz(c,on=r.randrange(2),T=-r.randrange(51)/6.0206,S=r.choice((.333,.5,.75,.9,.999)),mk=r.randrange(25)/12.0412)
        A=[10**r.uniform(-6,.6)*r.choice((0,1,1)) for _ in range(10)]; vgl([[A[q]*r.uniform(-1,1) for _ in range(64)] for q in range(10)])
    print('knee default ok',n)
    KN=sym['knie']
    for k in range(260):
        if k%2==0:
            for c in range(8):
                w=r.randrange(13); q=(f32(w/12),f32(3/w) if w else 0.); ref.kn[c]=q; s.st(KN+8*c,fb(q[0]),4); s.st(KN+8*c+4,fb(q[1]),4)
                setz(c,on=1,T=-r.randrange(51)/6.0206,S=r.choice((.333,.5,.75,.9,.999)),mk=r.randrange(25)/12.0412)
        # levels close to the threshold so that the soft range is hit
        A=[2**(ref.st[q if q<6 else 6+(q-6)//2][1]+r.uniform(-1.3,1.3)) for q in range(10)]; vgl([[A[q]*r.uniform(-1,1) for _ in range(64)] for q in range(10)])
    print('knee 0 to 12 dB ok',n)
    for c in range(8): ref.kn[c]=(.5,.5); s.st(KN+8*c,fb(.5),4); s.st(KN+8*c+4,fb(.5),4)
    # extreme values
    for v in (0.,-0.,1e-40,3e38,-3e38,math.inf,1.0): vgl([[v]*64 for _ in range(10)])
    # off: fades out, afterwards exactly unchanged and free of cost again
    for c in range(8): setz(c,on=0)
    k=0
    while s.ld(AK,4): vgl(b); k+=1
    c1=lauf(b); assert rdb()==[[f32(x) for x in q] for q in b]; print('fade-out blocks (short)',k,'then cycles',c1)
    for c in range(8):
        for d in range(8): setz(d,on=0)
        setz(c,on=1); vgl(b)
        if c in(0,7): print('only channel',c+1,'cycles',lauf(b)); 
        for d in range(8): ref.st[d][4:7]=[0.,0.,1.]; [s.st(KS+36*d+4*j,fb(ref.st[d][j]),4) for j in range(4,7)]
    print('blocks',n,'bit-exact, maximum cycles',mx,'share of 496000: %.1f %%'%(mx/4960))
