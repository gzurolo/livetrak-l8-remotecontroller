"""Version 1.49: fine values. Commands 22 (Hz), 23 (0.1 dB), 24 (compressor fine), coarse commands clear the fine value, loading, garbage data.
Reference for Zoom's EQ: Zoom's unchanged setter with the wanted values placed in its own tables."""
import io,contextlib,random,sys
SRC=open('t9.py').read().split("m0,w=state()")[0]
exec(SRC)
m0,w=state()
for i in range(11): w(SLOT+48*i+4,0)
m0=dict(m0); m0.update(SW)
# real EQ setters instead of the placeholders from t1
_go8=go8
def go8(m,c):
    alt={k:B2.pop(k) for k in (0xc048c9a0,0xc048c868,0xc048caec) if k in B2}
    try: return _go8(m,c)
    finally: B2.update(alt)
rec=lambda s,c:(s.ld(PR+104*c,4),s.ld(PR+104*c+4,4),fl(s,PR+104*c+8,12),fl(s,PR+104*c+56,12))
F=W0+352; r=random.Random(int(sys.argv[1]) if len(sys.argv)>1 else 5); n=0
sl=lambda ch:[ch] if ch<6 else [2*ch-6,2*ch-5]
tab=lambda a,i:struct.unpack_from('<f',raw,0xe003c+a+4*i-0xc050c7e0)[0]
TB=[('hi2',0xc054e9f8,(0x1181a048,24,3)),('mid2',0xc054ebe8,(0x1181a138,40,5)),('low2',0xc054eaf0,(0x1181a2c8,24,3))]
def nahk(a,b,e=2e-5): return all(abs(x-y)<=e*max(1,abs(y)) for x,y in zip(a,b))
def soll_eq(band,slot,t,hz=None,q=None):   # t tenths 0-300; hz frequency or None; q Q or None
    c,rr=divmod(t,5); nm,T,(b,st,k)=TB[band]; m=dict(SW)
    for i in range(4): m[0xc05568c4+i]=0xc04d45cc>>8*i&255
    def put(a,x):
        for i,y in enumerate(struct.pack('<f',x)): m[a+i]=y
    put(0xc054e900+4*c,(t-150)/10); v=tab(T,c); v=v+(tab(T,c+1)-v)*rr/5 if rr else v
    if band==1: 
        put(T+4*c,q or v)
        if hz: put(0xc0557890,hz)
    else: put(T+4*c,v*(hz/(10000 if band==0 else 100) if hz else 1))
    s=Sim(m,{**MA,**CP}); s.call(SET[nm][0],{'a4':slot,'b4':c,'a6':0}); return fl(s,b+st*slot,k)
def eq(s,band,slot): b,st,k=TB[band][2]; return fl(s,b+st*slot,k)
def stufe(hz): return min(120,1+math.floor(12*math.log2(hz/20)+.5))
def fein(s,ch): return [s.ld(F+20*ch+2*i,2) for i in range(7)]+[s.rb(F+20*ch+14+i) for i in range(6)]
HZ=lambda ch,wh,hz:cmd(22,ch+8*wh,hz>>7,hz&127)
DB=lambda ch,wh,t:cmd(23,ch+8*wh,t>>7,t&127)
KF=lambda ch,p,c,f:cmd(24,ch+8*p,c,f)
OKW=lambda s,ch:{x for x in s.writes if W0<=x<W0+512}<={W0+16*ch+i for i in range(16)}|{W0+128+12*ch+i for i in range(12)}|{F+20*ch+i for i in range(20)}
# ---- 22: Zoom's bands and low cut
for ch in range(8):
    for hz in [20,21,75,1000,2501,20479]+[r.randrange(20,20480) for _ in range(6)]:
        for wh in range(7):
            s=go8(m0,[HZ(ch,wh,hz)]); n+=1; f=fein(s,ch); assert f[wh]==hz and sum(1 for x in f if x)==1 and OKW(s,ch) and ('szene',) in s.log,(ch,hz,wh,f)
            st=s.rb(W0+16*ch+8+wh) if wh<4 else s.rb(W0+128+12*ch+4*(wh-4)+1); assert abs(st-stufe(hz))<=(0 if abs((12*math.log2(hz/20)+.5)%1-.5)<.499 else 1),(hz,st,stufe(hz))
            if wh==0:
                for q in sl(ch): assert nahk(fl(s,0x11819cf8+40*q,5),lc(float(hz)),3e-5),(ch,hz)
            elif wh<4:
                b=3-wh
                for q in sl(ch):
                    g=s.ld(0xc0416338+48*sl(ch)[0]+8*b,4); assert nahk(eq(s,b,q),soll_eq(b,q,5*g,hz)),(ch,hz,wh,eq(s,b,q),soll_eq(b,q,5*g,hz))
    s=go8(m0,[HZ(ch,2,19),HZ(ch,5,0)]); assert not any(W0<=x<W0+512 for x in s.writes)
print('command 22 ok',n,flush=True)
# ---- 23: gain
for ch in range(8):
    for t in [0,1,4,5,149,150,151,299,300]+[r.randrange(301) for _ in range(5)]:
        for wh in range(6):
            s=go8(m0,[DB(ch,wh,t)]); n+=1; c,rr=divmod(t,5); f=fein(s,ch); assert f[7+wh]==(4*c+rr if rr else 0) and sum(map(bool,f))==bool(rr) and OKW(s,ch) and ('szene',) in s.log
            if wh<3:
                assert s.ld(0xc0416338+48*sl(ch)[0]+8*wh,4)==c,(ch,t,wh,c,s.ld(0xc0416338+48*sl(ch)[0]+8*wh,4),s.log)
                for q in sl(ch): assert nahk(eq(s,wh,q),soll_eq(wh,q,t)),(ch,t,wh,eq(s,wh,q),soll_eq(wh,q,t))
            else: assert s.rb(W0+128+12*ch+4*(wh-3)+2)==c
    s=go8(m0,[DB(ch,1,301),DB(ch,4,383)]); assert not any(0xc0416300<=x<0xc0419e00 for x in s.writes)
# lock at the mixer: only the own slot counts
for ch in range(8):
    q=sl(ch)[0]
    for lk in range(10):
        m=dict(m0); m[SLOT+48*lk+4]=1
        for wh in (0,1,2):
            s=go8(m,[DB(ch,wh,201)]); n+=1; ok=s.ld(0xc0416338+48*q+8*wh,4)==40 and fein(s,ch)[7+wh]==161
            assert ok if lk!=q else (s.ld(0xc0416338+48*q+8*wh,4)==sum(m0.get(0xc0416338+48*q+8*wh+i,0)<<8*i for i in range(4)) and fein(s,ch)[7+wh]==0),(ch,lk,wh)
        s=go8(m,[DB(ch,4,201)]); assert fein(s,ch)[11]==161
print('command 23 ok',n,flush=True)
# ---- points: everything together, then coarse commands
def zielf(ch,s):
    o=[]; f=fein(s,ch)
    for p in range(3):
        an,fr,g,q=[s.rb(PB+12*ch+4*p+i) for i in range(4)]; e=f[10+p]-4*g
        o+=zoomf(float(f[4+p]) if 20<=f[4+p]<20480 else ton(fr or 69,20),((g-30)/2+(e/10 if 1<=e<=4 and g<60 else 0)) if an&1 else 0,ton(q or 29,.2))
    return o
def nahz(a,b): return all(abs(x-y)<=2e-5*max(1,abs(y)) for x,y in zip(a,b))
for ch in range(8):
    c=[]
    for p in range(3): c+=[HZ(ch,4+p,r.randrange(20,20480)),DB(ch,3+p,r.randrange(301)),cmd(19,ch,4*p+3,r.randrange(1,81)),cmd(19,ch,4*p,1)]
    s=m0
    for i in range(0,12,6): s=go8(s if isinstance(s,dict) else s.w,c[i:i+6])
    a,ra,cur,z=rec(s,ch); assert a==1 and nahz(z,zielf(ch,s)),(z,zielf(ch,s)); n+=1
    u=go8(s.w,[cmd(19,ch,1,50),cmd(19,ch,2,40),cmd(19,ch,6,60)]); f=fein(u,ch); assert f[4]==0 and f[10]==0 and f[11]==0 and f[5] and f[6] and nahz(rec(u,ch)[3],zielf(ch,u)); n+=1
    u=go8(s.w,[cmd(19,ch,2,61+1)]); assert fein(u,ch)==fein(s,ch)
print('points ok',n,flush=True)
# ---- frequency, Q and gain together; turning the knob at the mixer overrides the fine value; coarse commands clear it
for ch in range(8):
    q0=sl(ch)[0]
    for b in range(3):
        hz=r.randrange(30,15000); t=5*r.randrange(60)+r.randrange(1,5); s=go8(m0,[HZ(ch,3-b,hz),DB(ch,b,t)]+([cmd(18,ch,4,33)] if b==1 else [])); n+=1
        for q in sl(ch): assert nahk(eq(s,b,q),soll_eq(b,q,t,hz,ton(33,.2) if b==1 else None))
        neu=(t//5+7)%61; m=dict(s.w); z=Sim(m,{**MA,**CP}); z.call(SET[TB[b][0]][0],{'a4':q0,'b4':neu,'a6':0}); assert nahk(eq(z,b,q0),soll_eq(b,q0,5*neu,hz,ton(33,.2) if b==1 else None))
        u=go8(s.w,[cmd(6,q0,b,t//5)]); assert fein(u,ch)[7+b]==0 and nahk(eq(u,b,q0),soll_eq(b,q0,t//5*5,hz,ton(33,.2) if b==1 else None))
        u=go8(s.w,[cmd(18,ch,3-b,60)]); assert fein(u,ch)[3-b]==0 and fein(u,ch)[7+b]==4*(t//5)+t%5 and nahk(eq(u,b,q0),soll_eq(b,q0,t,ton(60,20),ton(33,.2) if b==1 else None))
    s=go8(m0,[HZ(ch,0,333)]); u=go8(s.w,[cmd(18,ch,0,0)]); assert fein(u,ch)[0]==0 and nahk(fl(u,0x11819cf8+40*q0,5),FEST[1])
print('EQ mixed ok',n,flush=True)
# ---- 24: compressor
OFS={2:14,3:15,4:7,5:13}
def ksoll(b):
    if not b[0]&0x80: b=[0,20,3,0,8,6]+[0]*10
    S=1-10/b[14] if 10<=b[14]<=200 else 1-1/RA[b[2]]; mk=(b[3]*5+(b[15] if b[15]<5 else 0))/10/LG
    return [b[0]&1,-b[1]/LG,S,mk,ms(AT[b[4]]+b[7]/10),ms(RL[b[5]]+b[13]*(2 if b[5]>11 else 1))]
def kgl(a,b): return a[0]==b[0] and all(abs(x-y)<=3e-6*max(.05,abs(y)) for x,y in zip(a[1:],b[1:]))
kb=lambda s,c:[s.rb(W0+16*c+i) for i in range(16)]
for ch in range(8):
    for p in (2,3,4,5):
        for i in range(14):
            c=r.randrange(LIM[p]); f=[0,r.randrange(10,201),10,200][i%4] if p==2 else r.randrange(5) if p==3 else [0,1,254,r.randrange(255)][i%4]
            s=go8(m0,[KF(ch,p,c,f)]); b=kb(s,ch); n+=1; assert b[p]==c and b[OFS[p]]==f and b[0]==0x80 and OKW(s,ch) and kgl(komp(s,ch),ksoll(b)),(ch,p,c,f,komp(s,ch),ksoll(b))
            u=go8(s.w,[cmd(16,ch,p,c)]); assert kb(u,ch)[OFS[p]]==0 and kgl(komp(u,ch),ksoll(kb(u,ch)))
            u=go8(s.w,[cmd(16,ch,1,9),cmd(16,ch,0,1)]); assert kb(u,ch)[OFS[p]]==f and kgl(komp(u,ch),ksoll(kb(u,ch)))
    s=go8(m0,[KF(ch,4,16,3),KF(ch,0,1,3),KF(ch,2,8,20),cmd(16,ch,4,16)]); b=kb(s,ch); assert b[4]!=16 and not b[7] and not b[14],b
print('command 24 ok',n,flush=True)
# ---- loading with fine values = the same as setting them one by one; garbage stays inside our own memory
def laden9(b): 
    m=dict(SW)
    for i,x in enumerate(b): m[W0+i]=x
    s=Sim(m,{**MA,0xc04bf848:alle}); s.writes={}; s.call(sym['laden7'],{},maxi=9000000); return s
mx=0
for t in range(14):
    b=[0]*512
    for c in range(8):
        k=[r.choice((0,128,129)),r.randrange(51),r.randrange(8),r.randrange(24),r.randrange(16),r.randrange(16),r.randrange(14),r.randrange(200),r.randrange(121)]+[0]*4+[r.randrange(150),r.choice((0,r.randrange(10,201))),r.randrange(5)]
        b[16*c:16*c+16]=k; hz=r.choice((0,r.randrange(20,20480))); 
        if hz: b[16*c+8]=stufe(hz)
        b[352+20*c:354+20*c]=[hz&255,hz>>8]
        for p in range(3):
            g=r.randrange(60); h=r.choice((0,r.randrange(20,20480))); b[128+12*c+4*p:132+12*c+4*p]=[r.randrange(2),stufe(h) if h else r.randrange(1,121),g,r.randrange(1,81)]; b[360+20*c+2*p:362+20*c+2*p]=[h&255,h>>8]; b[369+20*c+p]=r.choice((0,4*g+r.randrange(1,5),r.randrange(256)))
    s=laden9(b); n+=1; mx=max(mx,0xc0700000-s.minsp); assert not any(W0<=x<W0+512 for x in s.writes)
    for c in range(8):
        assert kgl(komp(s,c),ksoll(b[16*c:16*c+16])),(t,c,komp(s,c),ksoll(b[16*c:16*c+16])); hz=b[352+20*c]|b[353+20*c]<<8; code=b[16*c+8]
        for q in sl(c): assert nahk(fl(s,0x11819cf8+40*q,5),lc(float(hz) if hz else ton(code,20)) if code else FEST[1],3e-5)
        if any(b[128+12*c+4*p] for p in range(3)): assert nahz(rec(s,c)[3],zielf(c,s))
for t in range(20):
    s=laden9([r.randrange(256) for _ in range(512)]); n+=1; mx=max(mx,0xc0700000-s.minsp)
    bad=[hex(x) for x in s.writes if not(0x11819cf8<=x<0x11819cf8+400 or AK<=x<KS+288 or KN<=x<KN+64 or PR<=x<PR+832 or PS<=x<PS+320 or 0xc0600000<=x<0xc0700100)]; assert not bad,bad[:4]
    for c in range(8): assert all(math.isfinite(x) for x in rec(s,c)[3]+[y for y in komp(s,c)[1:]]) and 0<=komp(s,c)[2]<=1 and 0<komp(s,c)[4]<.4
    m=dict(s.w)
    for b_ in range(3):
        for slot in (0,7): z=Sim(m,{**MA,**CP}); z.call(SET[TB[b_][0]][0],{'a4':slot,'b4':r.randrange(61),'a6':0}); assert all(math.isfinite(x) for x in eq(z,b_,slot))
print('loading, garbage ok',n,'stack',mx)
