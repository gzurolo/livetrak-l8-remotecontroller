from t1 import *
n=bad=0; HOOK=0xc048b8a0
def run(t,rq,v,x,l,head=0,tail=0,rv=-30109):
    log=[]
    BM={0xc04c11d8:lambda s,R:(log.append(('post',R['a4'])),0)[1],0xc04e9c40:lambda s,R:(log.append(('send',R['a4'],R['b4'],R['a6'],R['b6'],R['a8'],R['b8'],R['a10'])),rv)[1]}
    s=Sim({},BM); s.exits=(0xc048b8c0,0xc048b8c4); sp=0xc0700000
    s.st(RING,head,4); s.st(RING+4,tail,4)
    for o,q,z in ((8,t,1),(9,rq,1),(10,v,2),(12,x,2),(14,l,2)): s.st(sp+o,q,z)
    s.writes={}; s.w0=dict(s.w)
    s.R=None
    try: s.call(E0,{'a0':-30004&M,'a1':1,'a11':0xc0111110},sp)
    except AssertionError as e:
        if 'reg' not in str(e) or "'a10'" not in str(e): raise     # a10 is free according to the dispatcher
    assert s.R['b15']==sp and s.R['b14']==0xc0583ea8 and s.R['a11']==0xc0111110
    a0=s.R['a0'] if s.exit==0xc048b8c4 else s.R['a4']
    return s,log,a0
G=[(12,1,2),(10,4,128),(1,1,128),(1,4,128),(10,1,61),(10,1,97),(10,3,61),(10,1,2),(1,1,1),(55,6,1),(6,1,128),(1,1,8),(2,8,128),(1,1,7),(216,8,128),(1,1,1),(8,6,128),(0,0,0),(8,5,121),(8,12,121),(128,16,16),(8,1,13),(56,160,128),(48,3,128),(48,25,255)]
r=random.Random(3); cases=[]
for op in range(0,28):
    g=G[op] if op<25 else (1,1,1)
    for tr in {0,max(0,g[0]-1),g[0],255}:
        for aux in {0,max(0,g[1]-1),g[1],255}:
            for v in {0,max(0,g[2]-1),g[2],255}: cases.append((0xC0,0x4D,aux<<8|v,op<<8|tr,12))
cases+=[(0xC0,0x4D,r.randrange(65536),r.randrange(0x1b00),12) for _ in range(3000)]
cases+=[(r.choice((0xC0,0x40,0xC1,0x21,0xA1)),r.choice((0x4C,0x4D,0x4E,0)),r.randrange(65536),r.choice((0,0x100,0x3f,0x40,0x41,0x42,0x4b,0x8000)),r.choice((0,1,11,12,13,63,64,65535))) for _ in range(6000)]
ok4d=0
for c in cases:
    for head,tail in ((0,0),(5,0),(8,0),(7,0),(0xffffffff,0xfffffffe),(3,0xfffffffb),(2,0xfffffffb)):
        if c[1]!=0x4D and head: continue
        for rv in ((0,-30109,-30004) if head==0 else (0,)):
            t,rq,v,x,l=c; s,log,a0=run(*c,head,tail,rv); n+=1
            op=x>>8; used=(head-tail)&M
            snd=('send',128,None,l,0,-2&M,0xc048a020,0xc043cf74); ra=0 if rv in(0,-30109) else rv&M
            ctx={0xc043cf74+i for i in range(12)}
            if t==0xC0 and rq==0x4C and x<0x40 and 1<=l<=63:
                want=[snd[:2]+(0xc0400000+(x<<16)+v,)+snd[3:]]; good=log==want and a0==ra and set(s.writes)<=ctx
            elif t==0xC0 and rq==0x4C and x==0x41 and 1<=l<=63:
                want=[snd[:2]+(0x11810000+v,)+snd[3:]]; good=log==want and a0==ra and set(s.writes)<=ctx
            elif t==0xC0 and rq==0x4D and l==12 and op<25 and (x&255)<G[op][0] and v>>8<G[op][1] and v&255<G[op][2] and used<8:
                want=([] if op==14 and head&3!=3 else [('post',EV)])+[snd[:2]+(RING,)+snd[3:]]; e=RING+16+4*(head&7); ok4d+=1
                good=log==want and a0==ra and s.ld(RING,4)==(head+1)&M and s.ld(RING+4,4)==tail and s.ld(e,4)==(x<<16|v) and set(s.writes)<=ctx|{RING+i for i in range(4)}|{e+i for i in range(4)}
            else: good=log==[('exit',0xc048b8c4)][:0] and a0==-30004&M and not s.writes
            if not good:
                bad+=1
                if bad<5: print('BAD',[hex(q) for q in c],head,tail,rv,log,hex(a0),len(s.writes))
print('USB cases',n,'accepted adjust commands',ok4d,'bad',bad)
# several commands at once, wrap-around of the ring counter
m,w=state(); m=dict(m); s=Sim(m,BASE); cs=[cmd(1,0,0,1),cmd(4,1,0,2),cmd(8,0,0,0),cmd(0,2,0,0),cmd(0,2,0,1),cmd(2,0,0,3),cmd(6,3,0,9),cmd(5,2,0,7)]
s.st(RING,3,4); s.st(RING+4,0xfffffffb,4)
for i,c in enumerate(cs): s.st(RING+16+4*((0xfffffffb+i)&7),c,4)
s.call(MH,{'a4':EV}); print('batch:',s.ld(RING+4,4)==3, s.ld(0xc0416540,4),s.ld(SLOT+48+36,4),s.ld(SLOT+96,4),s.ld(0xc0416630,4),s.ld(SLOT+96+32,4),[l[0] for l in s.log if l[0] in('szene','faderlampen','encoderlampen')])
