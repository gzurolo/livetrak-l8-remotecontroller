from t1 import *
def P_(name,regs,ret=None): return rec(name,regs,ret)
B2=dict(BASE); B2.update({0xc04c11d8:P_('post',['a4']),0xc04bf0f4:P_('typ',['a4']),0xc04dbbc0:P_('eng1',['a4','b4']),0xc04dbb34:P_('eng2',['a4','b4']),0xc04e3e04:P_('recall',['a4']),
 0xc04a79cc:P_('fenster',['a4','a6','b4']),0xc04ec0f4:P_('lampe',['a4','b4','a6']),0xc048c558:P_('rampe',['a4','b4']),0xc04818e4:P_('allesan',[]),0xc04970c8:P_('nr',['a4']),0xc04978ac:P_('laden',[])})
def go(m,cmds):
    m=dict(m); s=Sim(m,B2); s.st(RING,0,4); s.st(RING+4,0,4)
    for i in range(0,len(cmds),8):
        for c in cmds[i:i+8]:
            h=s.ld(RING,4); s.st(RING+16+4*(h&7),c,4); s.st(RING,h+1,4)
        if i==0: s.writes={}
        s.call(MH,{'a4':EV,'b4':7}); assert s.ld(RING,4)==s.ld(RING+4,4)
    return s
m,w=state(); n=0
real=lambda s:[l for l in s.log if l[0] not in('szene','encoderlampen','faderlampen','warte')]
ok=set(range(30))|set(range(37,55))
for code in range(55):
    for aux in range(6):
        s=go(m,[cmd(9,code,aux,0)]); e=code<<12
        want=[] if code not in ok else [('post',aux<<24|e)] if aux<5 else [('post',e),('post',1<<24|e)]
        assert s.log==want,(code,aux,s.log); n+=1
# rotary knob against Zoom's own routine c047d7e0
order=[0,1,5,4,3,2]   # table c0556028: send,pan,menu,low,mid,high
for i,p in enumerate(order):
    for d in range(-64,64):
        z=Sim({},B2)
        z.st(0xc0600000,i,1); z.st(0xc0600001,1 if d<0 else 0,1); z.st(0xc0600002,abs(d),1); z.call(0xc047d7e0,{'b4':0xc0600000})
        s=go(m,[cmd(10,p,0,d+64)]); assert s.log==z.log and len(z.log)==1,(p,d,s.log,z.log); n+=1
for t in range(8):
    assert real(go(m,[cmd(11,0,0,t)]))==[('typ',t)]; w(0xc0416638,t)
    for nr in range(2):
        d,lo,hi=struct.unpack_from('<3i',raw,0xe003c+0xc0550b58-0xc050c7e0+12*(2*t+nr))
        for v in range(1024):
            s=go(m,[cmd(12,nr,v>>7,v&127)]); a=0xc041663c+8*t+4*nr; n+=1
            if lo<=v<=hi: assert real(s)==[('eng%d'%(nr+1),0,v)] and s.ld(a,4)==v and {x&~3 for x in s.writes if 0xc0416000<=x<0xc0420000}=={a},(t,nr,v,s.log)
            else: assert real(s)==[] and not any(0xc0416000<=x<0xc0420000 for x in s.writes),(t,nr,v)
for k in range(7): assert real(go(m,[cmd(13,0,0,k)]))==[('recall',k)]
# scene
lim=[2,2]+[61]*6+[97,61,2,1]
def rng(i):
    if i<132: return (0,{83:2,107:3}.get(i,lim[i%12]-1))
    if i<193 or i>=212: return (0,127)
    if i in(193,211): return (0,1)
    if i==194: return (0,7)
    return struct.unpack_from('<2i',raw,0xe003c+0xc0550b58-0xc050c7e0+12*(i-195)+4)
rw=random.Random(7); W=[rw.randint(*rng(i)) for i in range(216)]   # made-up scene within the allowed ranges
def up(W): return [cmd(14,i,v>>7,v&127) for i,v in enumerate(W)]
s=go(m,up(W)+[cmd(15,0,0,0)])
assert [s.ld(0xc0416330+4*i,4) for i in range(216)]==W
assert all(not(0xc0416330+4*216<=x<0xc0416330+1380) for x in s.writes)
z=Sim(m,B2); z.call(0xc04e3f80,{}); print('Zoom ',z.log); print('ours',[l for l in s.log])
assert [l for l in z.log if l[0]!='laden']==[l for l in s.log if l[0] not in('szene','encoderlampen','faderlampen')]
print('writes outside scene/buffer:',sorted({hex(x&~3) for x in s.writes if not 0xc0416330<=x<0xc0416894 and not 0xc04b19c0<=x<0xc04b1b6c}))
def res(W,extra=None):
    s=go(m,(extra or up(W))+[cmd(15,0,0,0)]); return ('allesan',) in s.log, s
for i in range(216):
    lo,hi=rng(i)
    for v in {lo,hi,hi+1,lo-1 if lo else hi+1,1023,(lo+hi)//2}:
        X=list(W); X[i]=v; a,s=res(X); n+=1; assert a==(lo<=v<=hi),(i,v,a)
        if a: assert s.ld(0xc0416330+4*i,4)==v
        else: assert not any(0xc0416330<=x<0xc0416894 for x in s.writes),i
c=up(W)
for bad in (c[:-1],c[1:],c[:50]+c[51:],c[:50]+[c[50]]+c[50:],c[:9]+c[10:]+[c[9]],[]): assert not res(W,bad or [cmd(8,0,0,0)])[0]
assert res(W,c[:77]+c)[0]                       # started again
s=go(m,c+[cmd(15,0,0,0),cmd(15,0,0,0)]); assert s.log.count(('allesan',))==1
# display: only if page 3 is open and its window is registered
for seite in range(17):
    for fe in (0xc04a79cc,0,0xc04a6fc4):
        mm=dict(m); q=Sim(mm,{}); q.st(0xc0583ea8+892,seite,2); q.st(0xc043062c,fe,4); mm=q.w; on=seite==3 and fe==0xc04a79cc
        f=lambda c:[l[1:] for l in go(mm,c).log if l[0]=='fenster']
        d,lo,hi=struct.unpack_from('<3i',raw,0xe003c+0xc0550b58-0xc050c7e0+12*(2*q.ld(0xc0416638,4)))
        A=[(22,0,0),(23,0,0)] if on else []
        for nr in (0,1): assert f([cmd(12,nr,lo2>>7,lo2&127) for lo2 in [struct.unpack_from('<3i',raw,0xe003c+0xc0550b58-0xc050c7e0+12*(2*q.ld(0xc0416638,4)+nr))[1]]])==A[1:],(seite,fe)
        assert f([cmd(12,0,(hi+1)>>7,(hi+1)&127)])==[] and f([cmd(11,0,0,2)])==A and f(up(W)+[cmd(15,0,0,0)])==A and f([cmd(1,2,0,5)])==[]; n+=6
# idle
LE=struct.unpack_from('<I',raw,0xe003c+0xc05576e8-0xc050c7e0)[0]
s=Sim({},{}); seq=[20,20,5000,20,300,150]; it=iter([7]+seq*50); s.tstep=lambda s:next(it)
try: s.call(LE,{})
except StopIteration: pass
print('idle',s.ld(0xc04b1a00,4),s.ld(0xc04b1a04,4),'expected',7+sum(seq)*50,sum(x for x in seq if x<200)*50, {hex(x&~3) for x in s.writes})
# timing
import random
an,aus=struct.unpack_from('<2I',raw,0xe003c+0xc0555ff8+16-0xc050c7e0); r=random.Random(5); A=0xc04b19f0
got=[]; s=Sim({},{0xc050700c:lambda s,R:got.append((R['a4'],R['b4'],R['a6'],R['b6'],R['b3'])),0x80008f20:lambda s,R:got.append('ende')})
T=[1000]; s.tstep=lambda s:0; s.st(A,900,4); tot=cur=0; last=0; pv=900
for i in range(1,3100):
    s.tsc=T[0]&0xffffffff; t0=T[0]; args={'a4':1,'b4':2,'a6':3,'b6':4}; got.clear()
    s.call(an,args); assert got==[(1,2,3,4,0xfffffff0)] and s.ld(A+4,4)==(t0-pv)&M; pv=t0
    d=r.randrange(1000,400000); s.tsc=(t0+d)&M; s.call(aus,{}); tot=(tot+d)&M; cur=max(cur,d)
    if i%1024==0: last,cur=cur,0
    assert (s.ld(A+8,4),s.ld(A+12,4),s.ld(A+24,4),s.ld(A+28,4))==(tot,i,cur,last),i; T[0]+=400000; n+=1
assert {x&~3 for x in s.writes}-{0xc04b1bac}=={A+o for o in(0,4,8,12,24,28)}
print('checks',n,'all fine')
