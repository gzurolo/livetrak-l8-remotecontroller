from sim import *
import itertools,random
SLOT=0xc0416330
def rec(name,regs,ret=None):
    def f(s,R): s.log.append((name,)+tuple(R[r] for r in regs)); return ret
    return f
def glide(s,R): s.log.append(('gleit',R['a4'],R['b4'],R['b6'],R['a6']))
BASE={0xc04c1678:lambda s,R:R['b4'],0xc048c9a0:rec('eqL',['a4','b4']),0xc048c868:rec('eqM',['a4','b4','a6']),0xc048caec:rec('eqH',['a4','b4']),0xc04d1c60:lambda s,R:0,0xc04e60b8:glide,0xc0509614:lambda s,R:None,0xc04f8bc0:lambda s,R:s.log.append(('warte',R['a4'])),
 0xc04e4620:lambda s,R:s.log.append(('warte',R['a4'])),
 0xc04ec264:rec('mutelampen',['a4']),0xc0481558:rec('encoderlampen',[]),0xc0481660:rec('faderlampen',[]),0xc0480340:rec('szene',[]),
 0xc04df9e0:rec('original',['a4','b4']),0xc04d1264:rec('anzeige',['a4','b4']),0xc0481ca4:rec('lclampe',['a4']),0xc048bee8:rec('mastermute',['a4','b4','a6']),0xc04db950:rec('efxmute',['a4','b4','a6','b6','a8']),0xc048c66c:rec('efxmute2',['a4','b4','a6'])}
def state(mask=0x3c0,seed=0):
    r=random.Random(seed); m={}
    def w(a,v):
        for i in range(4): m[a+i]=v>>8*i&255
    for t in range(11):
        b=SLOT+48*t
        for o,mx in ((0,2),(4,2),(8,61),(12,61),(16,61),(20,61),(24,61),(28,61),(32,97),(36,61),(40,2),(44,2)): w(b+o,r.randrange(mx))
    for mix in range(5):
        for t in range(12): w(0xc0416540+48*mix+4*t,r.randrange(128))
    w(0xc0416630,r.randrange(128)); w(0xc0416634,r.randrange(2)); w(0xc041667c,r.randrange(2))
    for i in range(4): w(0xc0416680+4*i,r.randrange(128))
    w(0xc0419dd4,mask); w(0xc0419dc0,0); w(0xc0419dbc,0); return m,w
EV=0x7f5c8000; RING=0xc04b19c0
MH=struct.unpack_from('<I',raw,0xe003c+0xc055158c-0xc050c7e0)[0]
def mine(m,cmds):
    m=dict(m)
    s=Sim(m,BASE); s.st(RING,len(cmds),4); s.st(RING+4,0,4)
    for i,c in enumerate(cmds): s.st(RING+16+4*i,c,4)
    s.writes={}; s.call(MH,{'a4':EV,'b4':7}); 
    assert s.ld(RING+4,4)==len(cmds)
    return s
cmd=lambda op,t,aux,v:op<<24|t<<16|aux<<8|v
if __name__=='__main__':
    m,w=state()
    s=Sim(m,BASE); s.call(MH,{'a4':0x41234000,'b4':9}); print('foreign event',s.log)
    for n,c in (('ping',cmd(8,0,0,0)),('fader',cmd(1,2,1,100)),('fader st',cmd(1,6,0,100)),('master',cmd(2,0,0,90)),('efx',cmd(3,0,2,55)),('send st',cmd(4,8,0,33)),('pan',cmd(5,1,0,20)),('pan st',cmd(5,8,0,20)),('pan 2.',cmd(5,9,0,20)),('eq',cmd(6,3,1,44)),('eq st',cmd(6,6,2,44)),('lc',cmd(7,3,0,1)),('lc st',cmd(7,6,0,1)),('mute',cmd(0,3,0,0)),('mute',cmd(0,3,0,1)),('mute st',cmd(0,6,0,1)),('mute efx',cmd(0,10,0,1)),('mute efx',cmd(0,10,0,0)),('mute ma',cmd(0,11,0,1)),('mute ma',cmd(0,11,0,0))):
        s=mine(m,[c]); ch={}
        for a in s.writes:
            a&=~3
            old=sum(m.get(a+i,0)<<8*i for i in range(4)); new=s.ld(a,4)
            if old!=new and a!=RING+4: ch[hex(a)]=(old,new)
        print(n,ch,[tuple(hex(x) if isinstance(x,int) and x>9999 else x for x in l) for l in s.log],'stack',0xc0700000-s.minsp)
