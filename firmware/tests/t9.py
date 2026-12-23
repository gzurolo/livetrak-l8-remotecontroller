"""Version 1.48: commands 19 (EQ point), 20 (names), 21 (knee), loading, sample rate, protection, read range"""
import io,contextlib,random
with contextlib.redirect_stdout(io.StringIO()): from t8 import *
KN,PR,PS=sym['knie'],sym['prec'],sym['pstate']; n=0; r=random.Random(12)
def go8(m,c):
    save=dict(B2); B2.update(MA); B2.update(CP)
    try: return go3(m,c)
    finally: B2.clear(); B2.update(save)
def zoomf(f,g,q,rt=48000):
    s=Sim(dict(SW),{**MA,FN[3]:lambda s,R:rt}); s.call(0xc04d45cc,{'a4':0xc0600000,'b4':fb(f),'a6':fb(g),'b6':0,'b8':10,'a8':fb(q)}); c=fl(s,0xc0600000,5); return [1. if g==0 else c[0],c[1],c[2],c[4]]
ton=lambda k,b: b*2**((k-1)/12)
def ziel(by,rt=48000):   # twelve bytes -> twelve target values
    o=[]
    for p in range(3):
        an,f,g,q=by[4*p:4*p+4]; o+=zoomf(ton(f or 69,20),(g-30)/2 if an&1 else 0,ton(q or 29,.2),rt)
    return o
nah=lambda a,b:all(abs(x-y)<=3e-6*max(1,abs(y)) for x,y in zip(a,b))
PB=W0+128; NB=W0+224; VK=0xc0419c98
m0,w=state(); m0=dict(m0); m0.update(SW)
rec=lambda s,c:(s.ld(PR+104*c,4),s.ld(PR+104*c+4,4),fl(s,PR+104*c+8,12),fl(s,PR+104*c+56,12))
LIMP=[2,121,61,81]
for ch in range(8):
    for pt in range(3):
        for feld,werte in ((0,(0,1,2)),(1,(1,60,120)),(2,(0,30,60,61)),(3,(1,80,81))):
            for v in werte:
                s=go8(m0,[cmd(19,ch,4*pt+feld,v)]); n+=1; by=[s.rb(PB+12*ch+i) for i in range(12)]
                if v>=LIMP[feld]: assert not any(W0<=x<W0+352 or PR<=x<PR+832 for x in s.writes); continue
                e=[0]*12; e[4*pt:4*pt+4]=[0,69,30,29]; e[4*pt+feld]=v; assert by==e,(ch,pt,feld,v,by); assert ('szene',) in s.log
                an=feld==0 and v==1; assert (s.ld(PR+104*ch,4),s.ld(AK,4))==((1,1) if an else (0,0)),(ch,pt,feld,v)
                if an:
                    a,ra,cur,z=rec(s,ch); assert ra==1000 and nah(z,ziel(by)) and nah(cur,ziel([0]+by[1:4]+[0]*8 if pt==0 else by[:4*pt]+[0]+by[4*pt+1:]))
                    sl=[ch] if ch<6 else [2*ch-6,2*ch-5]
                    assert {x for x in s.writes if PS<=x<PS+320}=={PS+32*q+i for q in sl for i in range(32)}
    # running channel: change, switch off, switch on
    c=[cmd(19,ch,1,40),cmd(19,ch,2,50),cmd(19,ch,3,40),cmd(19,ch,0,1),cmd(19,ch,9,90),cmd(19,ch,10,8),cmd(19,ch,8,1)]
    s=go8(m0,c); a,ra,cur,z=rec(s,ch); by=[s.rb(PB+12*ch+i) for i in range(12)]; assert by==[1,40,50,40,0,0,0,0,1,90,8,29] and a==1 and nah(z,ziel(by)),by
    u=go8(s.w,[cmd(19,ch,0,0),cmd(19,ch,8,0)]); a,ra,c2,z=rec(u,ch); assert a==3 and ra==1000 and c2==cur and nah(z,ziel([u.rb(PB+12*ch+i) for i in range(12)])); assert all(z[4*p]==1. and z[4*p+2]==-z[4*p+3] for p in range(3)); n+=2
    # together with the audio processing: runs out exactly to "unchanged"
print('command 19 ok',n)
for v in range(13):   # larger values are already refused by the USB check (usb.py)
  for ch in range(8):
    s=go8(m0,[cmd(21,ch,0,v)]); n+=1
    assert s.rb(W0+16*ch+6)==v+1 and {x for x in s.writes if KN<=x<KN+64}=={KN+8*ch+i for i in range(8)} and ('szene',) in s.log
    h,k=fl(s,KN+8*ch,2); assert abs(h-v/12)<1e-6 and (v==0 or abs(k-3/v)<1e-6)
    if v==6: assert (h,k)==(.5,.5)
for i in range(128):
    v=r.randrange(256); s=go8(m0,[cmd(20,i,v>>4,v&15)]); n+=1; assert s.rb(NB+i)==v and s.rb(VK+i)==v and ('szene',) not in s.log and {x for x in s.writes if 0xc0416300<=x<0xc0419e00}=={NB+i,VK+i}
print('commands 20, 21 ok',n)
# loading: knee and points from the block; old scenes (all 0) = 6 dB, no points, no entry
def laden8(b352,vor=None,rt=48000):
    m=dict(SW); m.update(vor or {})
    for i,b in enumerate(b352): m[W0+i]=b
    s=Sim(m,{**MA,FN[3]:lambda s,R:rt,0xc04bf848:alle}); s.st(AK+8,1,4); s.writes={}; s.call(sym['laden7'],{},maxi=9000000); return s
s=laden8([0]*352); assert fl(s,KN,16)==[.5]*16 and not any(PR<=x<PR+832 for x in s.writes) and s.ld(AK+8,4)==0
for t in range(12):
    b=[0]*352
    for c in range(8):
        b[16*c+6]=r.choice((0,r.randrange(1,14),200))
        for p in range(3): b[128+12*c+4*p:132+12*c+4*p]=[r.randrange(2),r.randrange(1,121),r.randrange(61),r.randrange(1,81)]
    s=laden8(b); n+=1
    for c in range(8):
        k=b[16*c+6]; k=k-1 if 1<=k<=13 else 6; assert abs(fl(s,KN+8*c,1)[0]-k/12)<1e-6
        by=b[128+12*c:140+12*c]; on=any(by[4*p] for p in range(3)); a,ra,cur,z=rec(s,c); assert a==int(on) and (not on or nah(z,ziel(by)))
    # sample rate changes: Zoom's call per slot recalculates the points; then a scene without points: runs out
    q=Sim(s.w,{**MA,FN[3]:lambda s,R:44100}); 
    for slot in range(10): q.call(sym['lcinit'],{'a4':slot,'b4':0})
    for c in range(8):
        by=b[128+12*c:140+12*c]
        if any(by[4*p] for p in range(3)): assert nah(rec(q,c)[3],ziel(by,44100))
    u=laden8([0]*352,s.w)
    for c in range(8): assert u.ld(PR+104*c,4)==(3 if any(b[128+12*c+4*p] for p in range(3)) else 0)
mx=0
for t in range(20):   # garbage data
    s=laden8([r.randrange(256) for _ in range(352)]); mx=max(mx,0xc0700000-s.minsp); n+=1
    bad=[hex(x) for x in s.writes if not(0x11819cf8<=x<0x11819cf8+400 or AK<=x<KS+288 or KN<=x<KN+64 or PR<=x<PR+832 or PS<=x<PS+320 or 0xc0600000<=x<0xc0700100)]; assert not bad,bad[:4]
    for c in range(8):
        b=[s.rb(PB+12*c+i) for i in range(12)]; b=[x if i%4==0 or lo<=x<=hi else d for i,x in enumerate(b) for lo,hi,d in [((0,255,0),(1,120,69),(0,60,30),(1,80,29))[i%4]]]
        assert all(math.isfinite(x) for x in rec(s,c)[3]) and (not any(b[i]&1 for i in(0,4,8)) or nah(rec(s,c)[3],ziel(b)))
print('loading, sample rate, garbage data ok',n,'stack',mx)
# the protection also switches the points off; they stay off until someone explicitly switches them on
s=go8(m0,[cmd(19,2,0,1),cmd(19,7,4,1)]); s.st(0xc04b19c0+0,s.ld(0xc04b19c0,4),4)
an_,aus_=struct.unpack_from('<2I',raw,0xe003c+0xc0555ff8+16-0xc050c7e0); q=Sim(s.w,{0xc050700c:lambda s,R:0,0x80008f20:lambda s,R:0}); q.tstep=lambda s:0; t=5000; q.tsc=t; q.call(an_,{})
for i in range(4): t+=496000; q.tsc=t; q.call(an_,{}); q.tsc=t+450000; q.call(aus_,{})
assert q.ld(AK+8,4)==1 and [q.ld(PR+104*c,4) for c in range(8)]==[0]*8
u=go8(q.w,[cmd(19,2,2,50)]); assert u.ld(PR+208,4)==0 and u.ld(AK+8,4)==1
u=go8(u.w,[cmd(19,2,0,1)]); assert u.ld(PR+208,4)==1 and u.ld(AK+8,4)==0
print('protection ok')
