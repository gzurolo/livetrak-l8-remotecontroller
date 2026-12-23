"""Schedules the inner loop of the three EQ points (C674x, 66 iterations per slot) and writes schleife.json (schleife = loop).
Per point: y = (c0*x0 + w) + c1*(x1-y1), w for the next sample = c2*x1 + c4*y1 (x1, y1 before shifting). Point 2 runs one sample later, point 3 two.
Rule for interrupts: every register is only read until the new value is issued or from its arrival on."""
import random,sys,json
OPS=[]  # name,kind,dst,srcs,pred
def op(k,d,s,p=None): OPS.append((k,d,s,p))
B=[('x0','x1','P1','pA'),('P1','P2','Q1','pB'),('Q1','Q2','R1','pC')]
for i,(a,b,y1,p) in enumerate(B,1):
    t=lambda n:'%s_%d'%(n,i); C=lambda n:'c%d%d'%(i,n); w='w%d'%i
    op('mpysp',t('t1'),[C(0),a]); op('mpysp',t('t2'),[C(2),b]); op('mpysp',t('t3'),[C(4),y1]); op('subsp',t('d'),[b,y1]); op('mpysp',t('t4'),[C(1),t('d')])
    op('addsp',w,[t('t2'),t('t3')],p); op('addsp',t('s2'),[t('t1'),w]); op('addsp',y1,[t('s2'),t('t4')],p)
for d,s,p in (('x1','x0','pA'),('P2','P1','pA'),('Q2','Q1','pB'),('pB','pA',None),('pC','pB',None),('pS','pC',None)): op('mv',d,[s],p)
op('cmp','pA',['n']); op('sub','n',['n']); op('ldw','x0',['src']); op('stw',None,['R1','dst'],'pS'); op('b',None,[],'n')
LAT=dict(mpysp=4,addsp=4,subsp=4,mv=1,cmp=1,sub=1,ldw=5,stw=1,b=6)
W={o[1]:i for i,o in enumerate(OPS) if o[1]}
CARRY={'x0','x1','P1','P2','Q1','Q2','R1','w1','w2','w3','pA','pB','pC','pS','n'}
UN=dict(mpysp='M',addsp='LS',subsp='LS',mv='LSD',cmp='L',sub='LSD',ldw='D',stw='D',b='S')
def versuch(T,r):
    side={}
    for i,(k,d,s,p) in enumerate(OPS):
        if d is None: continue
        b=1 if d in('x0','x1','P1','w1') or d.endswith('_1') else 2 if d in('P2','Q1','w2') or d.endswith('_2') else r.choice((1,2))
        if r.random()<.12: b=3-b
        side[d]=b
    for c in ('pA','pB','pC','pS','n'): side[c]=r.choice((1,2))
    if max(sum(side[c]==z for c in('pA','pB','pC','pS','n')) for z in(1,2))>3: return
    side['src']=1; side['dst']=2
    for i in(1,2,3):
        for n,t in((0,'t1'),(1,'t4'),(2,'t2'),(4,'t3')): side['c%d%d'%(i,n)]=side['%s_%d'%(t,i)]
    t={}; U={}; X={}; RD={}
    def os(i): k,d,s,p=OPS[i]; return side[d] if d else 2 if k=='stw' else 1
    G=[]   # (i,j,c): t[j] >= t[i]+c
    for i,(k,d,ss,p) in enumerate(OPS):
        for x in set(ss+([p] if p else [])):
            if x not in W: continue
            w=W[x]; L=LAT[OPS[w][0]]
            if x in CARRY:
                if w!=i: G+= [(w,i,L-T),(i,w,0)]
                elif L>T: return
            else: G.append((w,i,L))
    lo=[0]*len(OPS); hi=[T-1]*len(OPS)
    def enger(lo,hi):
        while 1:
            n=False
            for i,j,c in G:
                if lo[i]+c>lo[j]: lo[j]=lo[i]+c; n=True
                if hi[j]-c<hi[i]: hi[i]=hi[j]-c; n=True
                if lo[j]>hi[j] or lo[i]>hi[i]: return False
            if not n: return True
    j=next(i for i,o in enumerate(OPS) if o[0]=='b'); lo[j]=hi[j]=T-6
    if not enger(lo,hi): return
    rest=set(range(len(OPS))); tiefe={}
    while rest:
        # tightest window first, random when equal
        i=min(rest,key=lambda j:hi[j]-lo[j]+r.random()*2-(5 if OPS[j][0]=='mpysp' else 0))
        k,d,s,p=OPS[i]; z=os(i); ok=False
        cr={x for x in s if side[x]!=z} if k not in('stw','ldw') else set()
        if k=='mpysp' and len(cr)>1 or len(cr)>1: return
        cand=list(range(lo[i],hi[i]+1))
        if len(cand)>1 and r.random()<.35: r.shuffle(cand)
        for c in cand:
            xs=X.setdefault((c,z),set())
            if len(xs|cr)>1: continue
            l2,h2=lo[:],hi[:]; l2[i]=h2[i]=c
            if not enger(l2,h2): continue
            if any(sum(1 for q in RD.get(c,[]) if q==x)>=4 for x in s): continue
            for u in r.sample(UN[k],len(UN[k])):
                if (c,z,u) in U or (u=='D' and cr): continue
                fc=lambda kk:kk in('addsp','subsp')
                if u in 'LS':
                    if fc(k) and U.get(((c+3)%T,z,u)) in('mv','cmp','sub'): continue
                    if not fc(k) and k!='b' and fc(U.get(((c-3)%T,z,u))): continue
                U[c,z,u]=k; xs|=cr; RD.setdefault(c,[]).extend(s); t[i]=c; ok=(z,u); lo,hi=l2,h2; break
            if ok: break
        if not ok: return
        tiefe[i]=(t[i],)+ok+(bool(cr),); rest.discard(i)
    return tiefe,side
def suche():
    for T in range(12,20):
        for seed in range(4000):
            e=versuch(T,random.Random(seed))
            if e: return T,e
if __name__=='__main__':
    T,(pl,side)=suche(); print('cycles per iteration',T)
    # registers: a10 a11-a15 b3 b15 b31 are off limits
    fa=['a%d'%i for i in list(range(3,10))+list(range(16,26))]; fb_=['b%d'%i for i in list(range(4,15))+list(range(16,31))]; ca=['a0','a1','a2']; cb=['b0','b1','b2']; reg={}
    for c in('pA','pB','pC','pS','n'): reg[c]=(ca if side[c]==1 else cb).pop(0)
    # intermediate values share registers when they do not overlap (from issue to the last read)
    for v in side:
        if v not in reg and '_' not in v: reg[v]=(fa if side[v]==1 else fb_).pop(0)
    bel={}
    for v in sorted((v for v in side if '_' in v),key=lambda v:pl[W[v]][0]):
        a=pl[W[v]][0]; e=max(pl[j][0] for j,o in enumerate(OPS) if v in o[2]); S='a' if side[v]==1 else 'b'
        for q,(s,iv) in bel.items():
            if s==S and all(e<=x or a>=y for x,y in iv): reg[v]=q; iv.append((a,e)); break
        else: q=(fa if S=='a' else fb_).pop(0); reg[v]=q; bel[q]=(S,[(a,e)])
    out=['pschleife:']
    for c in range(T):
        ops=[(i,pl[i]) for i in pl if pl[i][0]==c]; first=True
        for i,(_,z,u,x) in ops:
            k,d,s,p=OPS[i]; pr='[%s] '%reg[p] if p else ''; un='.%s%d'%(u,z)
            R=[reg[q] for q in s]
            if k in('mpysp','addsp') and x and side[s[0]]!=z: R=R[::-1]
            if k=='cmp': a='cmplt %s 2,%s,%s'%(un+('X' if x else ''),R[0],reg[d])
            elif k=='sub': a='sub %s %s,1,%s'%(un,R[0],reg[d])
            elif k=='ldw': a='ldw .D%dT%d *%s++(4),%s'%(side['src'],side['x0'],reg['src'],reg['x0'])
            elif k=='stw': a='stw .D%dT%d %s,*%s++(4)'%(side['dst'],side['R1'],reg['R1'],reg['dst'])
            elif k=='b': a='b %s pschleife'%un
            else: a='%s %s%s %s,%s'%(k,un,'X' if x else '',','.join(R),reg[d])
            out.append(('||' if not first else '')+'\t'+pr+a); first=False
        if first: out.append('\tnop 1')
    json.dump(dict(T=T,reg=reg,side=side,code=out),open('schleife.json','w')); print('\n'.join(out)); print(reg,len(out)-1,'instructions')
