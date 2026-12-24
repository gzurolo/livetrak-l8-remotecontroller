"""Version 1.50: packed extra values. Own Python model of the format against the firmware, plus Zoom's real routines for power-on and loading a project. Optional argument: random seed."""
import io,contextlib,random,sys
with contextlib.redirect_stdout(io.StringIO()):
    from t7 import *
    from t3 import go as go3, B2
r=random.Random(int(sys.argv[1]) if len(sys.argv)>1 else 5); n=0; LG=20*math.log10(2)
KN,PR,PS=sym['knie'],sym['prec'],sym['pstate']; VK=0x3524; MAG=0x3546384c
def go(m,c):
    save=dict(B2); B2.update(MA); B2.update(CP)
    for k in (0xc048c9a0,0xc048c868,0xc048caec): B2.pop(k,None)
    try: return go3(m if isinstance(m,dict) else m.w,c)
    finally: B2.clear(); B2.update(save)
m0,w=state()
for i in range(11): w(SLOT+48*i+4,0)
m0=dict(m0); m0.update(SW)
for i,x in enumerate(struct.pack('<I',MAG)): m0[W0+508+i]=x
sl=lambda ch:[ch] if ch<6 else [2*ch-6,2*ch-5]
# ---- model of the format: field -> (byte, bit, width, maximum)
FE=[(0,0,8,201),(0,8,7,120),(2,0,10,1000),(2,10,6,50),(4,0,11,2000),(4,11,4,13),(4,15,1,1),(6,0,15,20479),(8,0,15,20479),(10,0,15,20479),(12,0,15,20479),(17,0,7,80)]
for p in range(3): o=18+4*p; FE+=[(o,0,15,20479),(o,15,1,1),(o+2,0,9,300),(o+2,9,7,80)]
FE+=[(30,0,14,16383)]
def hol(b,f): o,s,w_,_=FE[f]; return int.from_bytes(b[o:o+2],'little')>>s&(1<<w_)-1
def setz(b,f,v):
    o,s,w_,_=FE[f]; x=int.from_bytes(b[o:o+2],'little'); x=x&~((1<<w_)-1<<s)|v<<s; b[o:o+2]=x.to_bytes(2,'little')
def modell(b,f,v):
    b=list(b); bb=bytearray(b)
    if v<=FE[f][3]:
        if f<7 and hol(bb,2)==0:
            for q,x in ((0,40),(1,0),(2,100),(3,20),(4,180),(5,0),(6,0)): setz(bb,q,x)
        if 12<=f<24:
            p=12+(f-12)//4*4
            if hol(bb,p+2)==hol(bb,p+3)==0: setz(bb,p,1016); setz(bb,p+1,0); setz(bb,p+2,150); setz(bb,p+3,29)
        setz(bb,f,v)
    return bytes(bb)
FELD=lambda ch,f,v:cmd(24,ch+8*f,v>>7,v&127)
kan=lambda s,ch:bytes(s.rb(W0+48*ch+i) for i in range(48)); alles=lambda s:bytes(s.rb(W0+i) for i in range(512))
def zufall(name=True):
    b=bytearray(48)
    if r.random()<.8:
        for f,lo in ((0,10),(1,0),(2,5),(3,0),(4,30),(5,0),(6,0)): setz(b,f,r.randrange(lo,FE[f][3]+1))
    for f in (7,8,9,10): setz(b,f,r.choice((0,r.randrange(20,20480))))
    for i in range(3): b[14+i]=r.choice((0,r.randrange(256)))
    setz(b,11,r.randrange(81))
    for p in range(3):
        if r.random()<.7:
            for f,lo in ((0,20),(1,0),(2,0),(3,1)): setz(b,12+4*p+f,r.randrange(lo,FE[12+f][3]+1))
    setz(b,24,r.randrange(16384)); b[32:48]=bytes(r.randrange(256) for _ in range(16)); return bytes(b)
def mitblock(B,m=None):
    m=dict(m or m0)
    for i,x in enumerate(b''.join(B)+bytes(124)+struct.pack('<I',MAG)): m[W0+i]=x
    return m
# ---- expected values
ms=lambda t:1-math.exp(-8/48000/(t/1000)); ton=lambda k,b:b*2**((k-1)/12)
def komp(s,c): return [s.ld(KS+36*c,4)]+[bf(s.ld(KS+36*c+o,4)) for o in (4,8,12,28,32)]
def ksoll(b):
    v=[hol(b,f) for f in range(7)]
    if v[2]==0: v=[40,0,100,20,180,0,0]
    S=1-1/1000 if v[0]==201 else 1-10/(v[0] if 10<=v[0]<=200 else 40)
    return [v[6],-min(50,v[3])/LG,S,min(120,v[1])/10/LG,ms(max(5,v[2])/10),ms(max(30,v[4]))]
kgl=lambda a,b:a[0]==b[0] and all(abs(x-y)<=3e-6*max(.05,abs(y)) for x,y in zip(a[1:],b[1:]))
def lc(f,rt=48000):
    s=Sim(dict(SW),{**MA,FN[3]:lambda s,R:rt}); s.call(0xc04d45cc,{'a4':0xc0600000,'b4':fb(f),'a6':0,'b6':0,'b8':3,'a8':0x3f34fdf4}); return fl(s,0xc0600000,5)
def fest(i): z=Sim({},{}); z.call(0xc048c344,{'a4':0,'b4':i}); return fl(z,0x11819cf8,5)
FEST=[fest(i) for i in range(3)]
hzok=lambda h:20<=h<=20479
def zoomf(f,g,q,rt=48000):
    s=Sim(dict(SW),{**MA,FN[3]:lambda s,R:rt}); s.call(0xc04d45cc,{'a4':0xc0600000,'b4':fb(f),'a6':fb(g),'b6':0,'b8':10,'a8':fb(q)}); c=fl(s,0xc0600000,5); return [1. if g==0 else c[0],c[1],c[2],c[4]]
def ziel(b,rt=48000):
    o=[]
    for p in range(3):
        f,an,g,q=[hol(b,12+4*p+i) for i in range(4)]; o+=zoomf(float(f) if hzok(f) else 1016.,((g if g<=300 else 150)-150)/10 if an else 0,ton(q if 1<=q<=80 else 29,.2),rt)
    return o
rec_=lambda s,c:(s.ld(PR+104*c,4),s.ld(PR+104*c+4,4),fl(s,PR+104*c+8,12),fl(s,PR+104*c+56,12))
def nahk(a,b,e=2e-5):   # corner frequency close to half the sample rate: huge coefficients, the last digit of tan() matters there
    if max(map(abs,b))>50: e=2e-3
    return all(abs(x-y)<=e*max(1,abs(y)) for x,y in zip(a,b))
tab=lambda a,i:struct.unpack_from('<f',raw,0xe003c+a+4*i-0xc050c7e0)[0]
TB=[('hi2',0xc054e9f8,(0x1181a048,24,3)),('mid2',0xc054ebe8,(0x1181a138,40,5)),('low2',0xc054eaf0,(0x1181a2c8,24,3))]
def soll_eq(band,slot,t,hz=None,q=None):   # Zoom's own setter with the wanted values in its tables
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
stufe=lambda s,ch,band:s.ld(0xc0416338+48*sl(ch)[0]+8*band,4)
def eqsoll(s,ch,band,slot):
    b=kan(s,ch); g=stufe(s,ch,band); d=b[14+band]-4*g; hz=hol(b,[10,9,8][band]); q=hol(b,11)
    return soll_eq(band,slot,5*g+(d if 1<=d<=4 and g<60 else 0),float(hz) if hzok(hz) else None,ton(q,.2) if band==1 and 1<=q<=80 else None)
def pruef(s,ch,was):
    b=kan(s,ch)
    if 'k' in was: assert kgl(komp(s,ch),ksoll(b)),(ch,komp(s,ch),ksoll(b))
    if 'n' in was: k=hol(b,5); k=k-1 if 1<=k<=13 else 6; h,q=fl(s,KN+8*ch,2); assert abs(h-k/12)<1e-6 and (k==0 or abs(q-3/k)<1e-6)
    if 'l' in was:
        h=hol(b,7)
        for q in sl(ch): assert nahk(fl(s,0x11819cf8+40*q,5),lc(float(h)) if hzok(h) else FEST[1],3e-5),(ch,h)
    if 'p' in was:
        a,ra,cur,z=rec_(s,ch); on=any(hol(b,13+4*p) for p in range(3))
        if on: assert a==1 and nahk(z,ziel(b)),(ch,a,z,ziel(b))
    for i in range(3):
        if str(i) in was:
            for q in sl(ch): assert nahk(eq(s,i,q),eqsoll(s,ch,i,q)),(ch,i,eq(s,i,q),eqsoll(s,ch,i,q))
WAS=['k']*5+['n','k','l','2','1','0','1']+['p']*12+['']
if __name__=='__main__':
    # ---- 1) every field in every channel, on an empty and on a full block: exactly these bits, the right effect
    for ch in range(8):
        for f in range(25):
            hi=FE[f][3]; lo={0:10,2:5,4:30,7:20,8:20,9:20,10:20,12:20,15:1,16:20,19:1,20:20,23:1}.get(f,0)
            for v in {lo,hi,r.randrange(lo,hi+1),min(hi+1,20479)}:
                for leer in (0,1):
                    B=[bytes(48) if leer else zufall() for _ in range(8)]; m=mitblock(B); s=go(m,[FELD(ch,f,v)]); n+=1
                    B[ch]=modell(B[ch],f,v); assert alles(s)==b''.join(B)+bytes(124)+struct.pack('<I',MAG),(ch,f,v,leer)
                    ex={x for x in s.writes if 0xc0416300<=x<0xc0419e00 and not W0<=x<W0+512}
                    if v>hi: assert not ex and not any(W0<=x<W0+512 for x in s.writes); continue
                    if f==24: assert ex=={W0+48*ch+30+VK,W0+48*ch+31+VK} and s.ld(W0+48*ch+30+VK,2)==int.from_bytes(B[ch][30:32],'little') and not {x for x in s.writes if 0x11810000<=x<0x11820000 or PR<=x<PR+832 or KS<=x<KS+288}
                    else: assert not ex and ('szene',) in s.log
                    if f!=6 and WAS[f]=='k': assert komp(s,ch)[0]==0 and kgl([ksoll(B[ch])[0]]+komp(s,ch)[1:],ksoll(B[ch])),(ch,f,v)   # switches nothing on
                    elif WAS[f]: pruef(s,ch,WAS[f])
    print('fields ok',n,flush=True)
    # ---- 2) gain of the Zoom bands: command 23, lock, turning the knob at the mixer, command 6
    for ch in range(8):
        q0=sl(ch)[0]
        for band in range(3):
            for t in [0,1,4,149,150,151,299,300]+[r.randrange(301) for _ in range(5)]:
                B=[zufall() for _ in range(8)]; s=go(mitblock(B),[cmd(23,ch+8*band,t>>7,t&127)]); n+=1; c,rr=divmod(t,5); b=bytearray(B[ch]); b[14+band]=4*c+rr if rr else 0; B[ch]=bytes(b)
                assert alles(s)[:384]==b''.join(B) and stufe(s,ch,band)==c; pruef(s,ch,str(band))
                u=go(s,[cmd(6,q0,band,c)]); assert kan(u,ch)[14+band]==0; pruef(u,ch,str(band))
            s=go(m0,[cmd(23,ch+8*band,301>>7,301&127)]); assert not any(0xc0416300<=x<0xc0419e00 for x in s.writes)
            for lk in range(10):
                m=dict(m0); m[SLOT+48*lk+4]=1; s=go(m,[cmd(23,ch+8*band,201>>7,201&127)]); n+=1; assert (kan(s,ch)[14+band]==161)==(lk!=q0) and (stufe(s,ch,band)==40)==(lk!=q0 or stufe(Sim(m0,{}),ch,band)==40)
    print('gains ok',n,flush=True)
    # ---- 3) names
    for i in range(128):
        v=r.randrange(256); s=go(m0,[cmd(20,i,v>>4,v&15)]); n+=1; a=W0+48*(i>>4)+32+(i&15); assert s.rb(a)==v==s.rb(a+VK) and ('szene',) not in s.log and {x for x in s.writes if 0xc0416300<=x<0xc0419e00}=={a,a+VK}
    # ---- 4) loading: valid blocks, garbage data, no mark
    def alle(s,R): s.log.append(('zoom',))
    NUR=lambda x:0x11819cf8<=x<0x11819cf8+400 or AK<=x<KS+288 or KN<=x<KN+64 or PR<=x<PR+832 or PS<=x<PS+320 or 0xc0600000<=x<0xc0700100
    def laden(m,rt=48000): s=Sim(dict(m),{**MA,FN[3]:lambda s,R:rt,0xc04bf848:alle,0xc05051e0:mset}); s.st(AK+8,1,4); s.writes={}; s.call(sym['laden7'],{},maxi=9000000); assert s.log[-1]==('zoom',); return s
    def mset(s,R):
        assert R['b4']==0
        for i in range(R['a6']): s.st(R['a4']+i,0,1); s.writes[R['a4']+i]=0
        return R['a4']
    mx=0
    for t in range(30):
        m=mitblock([zufall() if t else bytes(48) for _ in range(8)]); s=laden(m); n+=1; mx=max(mx,0xc0700000-s.minsp); assert all(map(NUR,s.writes)) and s.ld(AK+8,4)==0
        for ch in range(8):
            pruef(s,ch,'knlp'); on=any(hol(kan(s,ch),13+4*p) for p in range(3)); assert s.ld(PR+104*ch,4)==int(on)
        for i,rt in ((0,44100),(2,96000)):
            q=Sim(s.w,{**MA,FN[3]:lambda s,R:rt})
            for slot in range(10): q.call(sym['lcinit'],{'a4':slot,'b4':i})
            for ch in range(8):
                b=kan(s,ch); h=hol(b,7)
                for z in sl(ch): assert nahk(fl(q,0x11819cf8+40*z,5),lc(float(h),rt) if hzok(h) else FEST[i],3e-5)
                if s.ld(PR+104*ch,4): assert nahk(rec_(q,ch)[3],ziel(b,rt))
        u=dict(s.w); u.update({k:v for k,v in mitblock([bytes(48)]*8).items() if W0<=k<W0+512}); u=laden(u)
        for ch in range(8): assert u.ld(PR+104*ch,4)==(3 if s.ld(PR+104*ch,4) else 0) and komp(u,ch)[0]==0
    for t in range(30):
        m=mitblock([bytes(r.randrange(256) for _ in range(48)) for _ in range(8)]); s=laden(m); n+=1; mx=max(mx,0xc0700000-s.minsp); assert all(map(NUR,s.writes))
        for ch in range(8): pruef(s,ch,'knlp'); k=komp(s,ch); assert all(map(math.isfinite,k)) and 0<=k[2]<=1 and 0<k[4]<.4 and 0<k[5]<.4
        for band in range(3):
            for slot in (0,7): z=Sim(dict(s.w),{**MA,**CP}); z.call(SET[TB[band][0]][0],{'a4':slot,'b4':r.randrange(61),'a6':0}); assert all(map(math.isfinite,eq(z,band,slot)))
    def alt149():     # area as filled by 1.49: everything loud and on
        b=bytearray(512)
        for c in range(8): b[16*c:16*c+16]=bytes([0x81,50,7,24,0,0,13,0,120,60,60,60,80,0,200,4]); b[128+12*c:140+12*c]=bytes([1,60,60,1]*3); b[224+16*c:240+16*c]=b'\xd1Alter Name 1234'; b[352+20*c:372+20*c]=bytes(r.randrange(256) for _ in range(20))
        return bytes(b)
    LEER=bytes(508)+struct.pack('<I',MAG)
    for alt in (alt149(),bytes(512),bytes(r.randrange(256) for _ in range(512))):
        m=dict(m0); 
        for i,x in enumerate(alt): m[W0+i]=x
        s=laden(m); n+=1; assert alles(s)==LEER
        for ch in range(8): pruef(s,ch,'knl'); assert s.ld(PR+104*ch,4)==0 and komp(s,ch)[0]==0
    print('loading ok',n,'stack',mx,flush=True)
    # ---- 5) Zoom's real routines: power-on (9 blocks), loading a project, check and defaults
    def cpy(s,R):
        b=[s.rb(R['b4']+i) for i in range(R['a6'])]
        for i,x in enumerate(b): s.st(R['a4']+i,x,1); s.writes[R['a4']+i]=x
        return R['a4']
    K={0xc050a8a0:cpy,0xc05051e0:mset,0xc0509614:lambda s,R:0}; REC=0xc03f2380
    def zoomblock(ext):
        b=bytearray(868)
        for q in range(10):
            for j,v in ((2,30),(4,30),(6,30),(8,48)): struct.pack_into('<I',b,48*q+4*j,v)
        return bytes(b)+ext
    for t in range(6):
        ex=[(LEER,alt149(),bytes(512),b''.join(zufall() for _ in range(8))+bytes(r.randrange(256) for _ in range(124))+struct.pack('<I',MAG))[r.randrange(4) if t else i%4] for i in range(9)]
        m={}
        for i,e in enumerate(ex):
            for j,x in enumerate(zoomblock(e)): m[REC+1380*i+j]=x
        s=Sim(m,K); s.call(0xc04c75ec,{'a4':REC},maxi=9000000); n+=1
        for i,e in enumerate(ex):
            g=bytes(s.rb(REC+1380*i+j) for j in range(1380)); assert g[868:]==(e if e[-4:]==struct.pack('<I',MAG) else LEER),(t,i)   # Zoom checks its own values in front of it
        for e in ex:
            m={0xc0600000+j:x for j,x in enumerate(zoomblock(e))}; s=Sim(m,K); s.call(0xc04cedb8,{'a4':0xc0600000},maxi=9000000); n+=1
            assert bytes(s.rb(0xc0600000+j) for j in range(868,1380))==(e if e[-4:]==struct.pack('<I',MAG) else LEER)
    s=Sim({0xc0600000+j:255 for j in range(600)},K); s.call(sym['zneu'],{'a4':0xc0600000}); assert bytes(s.rb(0xc0600000+j) for j in range(600))==LEER+b'\xff'*88
    print('power-on, loading a project ok',n,flush=True)
    # ---- 6) protection switches off; other values switch nothing on again
    s=go(m0,[FELD(2,13,1),FELD(7,17,1),FELD(3,6,1)]); assert komp(s,3)[0]==1 and s.ld(PR+208,4)==1
    an_,aus_=struct.unpack_from('<2I',raw,0xe003c+0xc0555ff8+16-0xc050c7e0); q=Sim(s.w,{0xc050700c:lambda s,R:0,0x80008f20:lambda s,R:0}); q.tstep=lambda s:0; t=5000; q.tsc=t; q.call(an_,{})
    for i in range(4): t+=496000; q.tsc=t; q.call(an_,{}); q.tsc=t+450000; q.call(aus_,{})
    assert q.ld(AK+8,4)==1 and [q.ld(PR+104*c,4) for c in range(8)]==[0]*8 and komp(q,3)[0]==0
    u=go(q,[FELD(2,14,250),FELD(3,3,30)]); assert u.ld(PR+208,4)==0 and komp(u,3)[0]==0 and u.ld(AK+8,4)==1
    u=go(u,[FELD(2,13,1)]); assert u.ld(PR+208,4)==1 and u.ld(AK+8,4)==0
    u=go(q,[FELD(3,6,1)]); assert komp(u,3)[0]==1 and u.ld(AK+8,4)==0
    # ---- 7) everything mixed: many commands in a row against the model
    for t in range(6):
        B=[bytes(48)]*8; m=mitblock(B)
        for k in range(12):
            c=[]
            for _ in range(8):
                ch=r.randrange(8); f=r.randrange(25); v=r.randrange(FE[f][3]+1); c.append(FELD(ch,f,v)); B[ch]=modell(B[ch],f,v)
            s=go(m,c); m=s.w; n+=1
        assert alles(s)[:384]==b''.join(B); L_=laden(m)
        for ch in range(8):
            if hol(B[ch],6): assert kgl(komp(L_,ch),komp(s,ch))
    print('ALL OK',n)
