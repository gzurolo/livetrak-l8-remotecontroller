import io,contextlib,random
with contextlib.redirect_stdout(io.StringIO()):
    from t7 import *
    from t3 import go as go3, B2
n=0; r=random.Random(9); LG=20*math.log10(2)
AT=[.5,1,1.5,2,3,4,5,7,10,15,20,30,40,60,80,100]; RL=[30,40,60,80,110,145,180,220,300,440,600,800,1000,1300,1600,2000]; RA=[1.5,2,3,4,6,10,20,1000]; LIM=[2,51,8,25,16,16]
ms=lambda t:1-math.exp(-8/48000/(t/1000)); near=lambda x,y:abs(x-y)<=2e-6*max(1,abs(y))
def lc(f,rt=48000):
    s=Sim(dict(SW),{**MA,FN[3]:lambda s,R:rt}); s.call(0xc04d45cc,{'a4':0xc0600000,'b4':fb(f),'a6':0,'b6':0,'b8':3,'a8':0x3f34fdf4}); return fl(s,0xc0600000,5)
def fest(i): z=Sim({},{}); z.call(0xc048c344,{'a4':0,'b4':i}); return fl(z,0x11819cf8,5)
def komp(s,c): return [s.ld(KS+36*c,4)]+[bf(s.ld(KS+36*c+o,4)) for o in (4,8,12,28,32)]
def soll(b):
    if not b[0]&0x80: b=[0,20,3,0,8,6]
    return [b[0]&1,-b[1]/LG,1-1/RA[b[2]],b[3]*.5/LG,ms(AT[b[4]]),ms(RL[b[5]])]
def gleich(a,b): return a[0]==b[0] and all(near(x,y) for x,y in zip(a[1:],b[1:]))
# lcinit: Zoom's call when the sample rate changes
FEST=[fest(i) for i in range(3)]
for i,rt in enumerate((44100,48000,96000)):
    for slot in range(10):
        ch=slot-(slot>6)-(slot>8)
        for code in (0,13,24,60,120,121,255):
            m=dict(SW); m[W0+16*ch+8]=code; s=Sim(m,{**MA,FN[3]:lambda s,R:rt}); s.call(sym['lcinit'],{'a4':slot,'b4':i}); a=0x11819cf8+40*slot
            assert fl(s,a,5)==(FEST[i] if not 1<=code<=120 else lc(bf(fb(20*2**((code-1)/12))),rt)) or 1<=code<=120 and all(near(x,y) for x,y in zip(fl(s,a,5),lc(20*2**((code-1)/12),rt))),(rt,slot,code)
            assert {x for x in s.writes if 0x11810000<=x<0x11820000}=={a+k for k in range(20)}; n+=1
# laden7: after scene/project/power-on
def alle(s,R): s.log.append(('zoom',))
def laden(ext):
    m=dict(SW)
    for i,b in enumerate(ext): m[W0+i]=b
    for c in range(8):       # any state before
        for o,v in ((0,1),(4,fb(-3.)),(8,fb(.5)),(12,fb(1.)),(28,fb(.1)),(32,fb(.1))):
            for k in range(4): m[KS+36*c+o+k]=v>>8*k&255
    s=Sim(m,{**MA,0xc04bf848:alle}); s.call(sym['laden7'],{},maxi=4000000); return s
for t in range(30):
    ext=[]
    for c in range(8): ext+=[r.choice((0x80,0x81,0,1)),r.randrange(51),r.randrange(8),r.randrange(25),r.randrange(16),r.randrange(16),0,0]+[r.choice((0,r.randrange(1,121))) for _ in range(4)]+[0]*4
    if t==0: ext=[0]*128
    s=laden(ext); assert s.log==[('zoom',)]
    for c in range(8): assert gleich(komp(s,c),soll(ext[16*c:16*c+6])),(t,c,komp(s,c),soll(ext[16*c:16*c+6]))
    for slot in range(10):
        ch=slot-(slot>6)-(slot>8); f=ext[16*ch+8]; assert all(near(x,y) for x,y in zip(fl(s,0x11819cf8+40*slot,5),lc(20*2**((f-1)/12)) if f else FEST[1]))
    assert not any(W0<=x<W0+128 for x in s.writes); n+=1
KN,PR,PS=sym['knie'],sym['prec'],sym['pstate']; mx=0xc0700000-s.minsp
for t in range(40):          # garbage data: nothing outside our own memory, values stay within the allowed range
    s=laden([r.randrange(256) for _ in range(128)]); bad=[hex(x) for x in s.writes if not(0x11819cf8<=x<0x11819cf8+400 or AK<=x<KS+288 or KN<=x<KN+64 or PR<=x<PR+832 or PS<=x<PS+320 or 0xc0600000<=x<0xc0700100)]
    assert not bad,bad[:5]; n+=1
# command 16: value goes into the block, the first time with the default values; command 18: block and filter
m0,w=state(); m0=dict(m0); m0.update(SW)
import t3
def go(m,c):
    save=dict(B2); B2.update(MA); 
    for k in (0xc048c9a0,0xc048c868,0xc048caec): B2.pop(k,None)
    B2.update(CP)
    try: return go3(m,c)
    finally: B2.clear(); B2.update(save)
for ch in range(8):
    for p in range(6):
        for v in {0,1,LIM[p]-1,LIM[p],127}:
            s=go(m0,[cmd(16,ch,p,v)]); b=[s.rb(W0+i) for i in range(128)]; e=[0]*128
            if v<LIM[p]:
                e[16*ch:16*ch+6]=[0x80,20,3,0,8,6]; e[16*ch+p]=v|(0x80 if p==0 else 0); assert ('szene',) in s.log
            assert b==e,(ch,p,v,b[16*ch:16*ch+16]); n+=1
            q=go(s.w,[cmd(16,ch,1,33),cmd(16,ch,0,1),cmd(16,ch,5,2)]); b=[q.rb(W0+16*ch+i) for i in range(6)]; assert b[0]==0x81 and b[1]==33 and b[5]==2 and (p in(0,1,5) or v>=LIM[p] or b[p]==v)
            z=laden([q.rb(W0+i) for i in range(128)]); assert gleich(komp(z,ch),soll(b)) and gleich([q.ld(KS+36*ch,4)]+[bf(q.ld(KS+36*ch+o,4)) for o in(4,8,12,28,32)],soll(b)) if ch<2 else True
AD={0:(0x1181a048,24,3),1:(0x1181a138,40,5),2:(0x1181a2c8,24,3)}
for ch in range(8):
    sl=[ch] if ch<6 else [2*ch-6,2*ch-5]
    for p in range(5):
        for v in (0,1,25,60,79,80,81,120):
            pre=dict(m0); pre[W0+16*ch+10]=50 if p==4 else 0
            s=go(pre,[cmd(18,ch,p,v)]); n+=1
            assert s.rb(W0+16*ch+8+p)==v and ('szene',) in s.log
            tg={x for x in s.writes if 0x11810000<=x<0x11820000}
            if p==0: want={0x11819cf8+40*q+i for q in sl for i in range(20)}
            else:
                bnd={1:2,2:1,3:0,4:1}[p]; A,st,k=AD[bnd]; want={A+st*q+i for q in sl for i in range(4*k)}
                g=s.ld(0xc0416338+48*sl[0]+8*bnd,4); by={8+i:s.rb(W0+16*ch+8+i) for i in range(5)}
                for q in sl: assert fl(s,A+st*q,k)==ko({0:'hi2',1:'mid2',2:'low2'}[bnd],q,g,by),(ch,p,v)
            assert tg==want,(ch,p,v,len(tg),len(want))
print('extra values: cases',n,'ok, stack',mx)
