"""Interpreter for Zoom's real code (disassembly of your own dump) plus our own code from the built image."""
import os,pickle,re,struct,subprocess
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'work'))   # see prepare.py
OBJDUMP=os.environ.get('TIC6X_OBJDUMP',os.environ.get('TIC6X','tic6x-elf-')+'objdump')
M=0xffffffff
S=pickle.load(open('listing.pkl','rb'))
raw=open('main_raw.bin','rb').read()
P={}
for i,(a,t) in enumerate(S): P[a]=[t,None]
for i,(a,t) in enumerate(S[:-1]): P[a][1]=S[i+1][0]
E0,E1=0xc04ba7c0,0xc04bac00
open('code.bin','wb').write(raw[0x10990:0x10990+0xcf6a0])
PL={}
for l in open('h.ld'):
    m=re.match(r' \.(\w+) (0xc0\w+) :',l)
    if m: PL[m[1]]=int(m[2],16)
SY=dict((l.split()[-1],int(l.split()[0],16)) for l in subprocess.run([OBJDUMP,'-t','h.elf'],capture_output=True,text=True).stdout.split('\n') if re.match('[0-9a-f]{8} ',l))
OWN=[(a,SY['halbton'] if n=='text2' else a+os.path.getsize(n+'.bin')) for n,a in PL.items() if n not in('tab','kdaten','pdaten','prec','feind')]
NEU=(PL['neu'],0)
PEQ=(0xc04c6a60,0xc04c6cc0)
for O0,O1 in OWN:
    o=subprocess.run([OBJDUMP,'-z','-D','-b','binary','-m','tic6x','-EL','--adjust-vma=0xc043d140','--start-address=%d'%O0,'--stop-address=%d'%O1,'code.bin'],capture_output=True,text=True).stdout
    for x in [x for x in P if O0<=x<O1]: del P[x]
    for l in o.split('\n'):
        if l.strip().startswith('%x:'%O0): l=l.replace('|| ','')   # the listing refers to Zoom's packet before it
        assert 'undefined' not in l and ('||' not in l or O0==PEQ[0]) and 'fetch packet' not in l,l
        m=re.match(r'\s*(c0[0-9a-f]{6}):\t([0-9a-f]{8})\s*\t(.*)',l)
        if m: P[int(m[1],16)]=[m[3].strip(),int(m[1],16)+4]
for _,O1 in OWN:   # '||' comes from the instruction before it, which is now our own code without the parallel bit
    if O1 in P and P[O1][0].startswith('|| '): P[O1][0]=P[O1][0][3:]
isown=lambda a:any(x<=a<y for x,y in OWN)
# hook branch from the image
def seg(a):
    for b,l,f in ((0xc043d140,0xcf6a0,0x10990),(0xc050c7e0,0x4b284,0xe003c)):
        if b<=a<b+l: return f+a-b
PROT=set()
for l in open('main.asm'):
    if 'fetch packet header' in l:
        h=int(re.search(r'header 0x([0-9a-f]+)',l)[1],16)
        if h>>20&1: PROT.add(int(l[:8],16)&~31)
PROT-={x for x in PROT if isown(x)}
for x,y in ((0xc04ed8d0,'zpruef'),(0xc04ed674,'zneu'),(0xc0481944,'laden7'),(0xc04ddd30,'lcinit')): P[x][0]=re.sub('0xc0[0-9a-f]{6}',hex(SY[y]),P[x][0])   # branch targets as in the image
import ctypes,math
def f32(x):
    try: return struct.unpack('<f',struct.pack('<f',x))[0]
    except OverflowError: return math.copysign(math.inf,x)
fb=lambda x:struct.unpack('<I',struct.pack('<f',f32(x)))[0]
bf=lambda i:struct.unpack('<f',struct.pack('<I',i&M))[0]
UNIT={'mpysp':'M','mpy':'M','addsp':'LS','subsp':'LS','intsp':'L','sptrunc':'L'}
rx=re.compile(r'^(\|\| )?(?:\[(!?)(\w+)\] )?(\w+)(?: \.\w+)?(?: (.*))?$')
D={}
def dec(a):
    if a not in D:
        t,n=P[a]; m=rx.match(t); ops=[]; d=0; cur=''
        for ch in m[5] or '':
            if ch=='(': d+=1
            if ch==')': d-=1
            if ch==',' and not d: ops.append(cur); cur=''
            else: cur+=ch
        if cur: ops.append(cur)
        D[a]=(bool(m[1]),m[2],m[3],m[4],ops,n)
    return D[a]
ENTER={NEU[0]}   # eqhaken is reached via Zoom's dispatcher
class Sim:
    def __init__(s,mem=None,mocks=None):
        s.w=dict(mem or {}); s.log=[]; s.mocks=mocks or {}; s.writes={}; s.minsp=1<<33; s.tsc=0; s.tstep=lambda s:20
    def rb(s,a): 
        a&=M
        if a in s.w: return s.w[a]
        o=seg(a); return raw[o] if o is not None else 0
    def ld(s,a,n): 
        assert a%n==0 or n==8,('unaligned',hex(a),n); return sum(s.rb(a+i)<<8*i for i in range(n))
    def st(s,a,v,n):
        for i in range(n): s.w[(a+i)&M]=v>>8*i&255
    def call(s,pc,args,sp=0xc0700000,maxi=400000):
        R=s.R={x+str(i):(0xdead0000 if x=='a' else 0xbeef0000)+i for x in 'ab' for i in range(32)}
        R['b15']=sp; R['b14']=0xc0583ea8; R['b3']=0xfffffff0; R.update(args); sv={k:R[k] for k in ['a%d'%i for i in range(10,16)]+['b%d'%i for i in range(10,16)]}
        s.go(pc,maxi)
        for k in sv: assert R[k]==sv[k],('reg',k,hex(R[k]),hex(sv[k]))
        return R['a4']
    def go(s,pc,maxi):
        R=s.R; cyc=0; pend=[]; brs=[]; own=isown
        shadow=[]
        for _ in range(maxi):
            due=[b for b in brs if b[0]<=cyc]
            if due:
                b=due[0]; brs=[x for x in brs if x is not b]
                for p in [p for p in pend if p[0]<=cyc]: R[p[1]]=p[2]; pend.remove(p)
                if R.get(None): pass
                src=pc; pc=b[1]
                if pc==0xfffffff0:
                    for p in pend: R[p[1]]=p[2]
                    return
                if pc in s.exits: s.exit=pc; s.log.append(('exit',pc)); return
                if pc in s.mocks or pc not in P:
                    f=s.mocks.get(pc)
                    if f is None: raise Exception('call '+hex(pc)+' from '+hex(b[2]))
                    for p in pend: R[p[1]]=p[2]
                    pend=[]; r=f(s,R); ret=R['b3']
                    if own(ret): s.clob()
                    if r is not None: R['a4']=r&M
                    brs=[]; pc=ret
                    if pc==0xfffffff0: return
                elif own(pc) and own(b[2])==False and pc!=E0 and b[3] and pc not in ENTER:
                    # return from Zoom's code into ours: destroy the volatile registers
                    keep=R['a4']; 
                    for p in pend: R[p[1]]=p[2]
                    pend=[]; keep=R['a4']; s.clob(); R['a4']=keep
            for p in [p for p in pend if p[0]<=cyc]: R[p[1]]=p[2]; pend.remove(p)
            if s.irq and not brs and s.irq():   # interrupt: everything on its way arrives first
                for p in sorted(pend,key=lambda p:p[0]): R[p[1]]=p[2]
                pend=[]
            # collect the execute packet
            pk=[pc]; n=P[pc][1]
            while n in P and dec(n)[0]: pk.append(n); n=P[n][1]
            out=[]; dp=[]; adv=1; nx=n; mw=[]; cp=False
            for a in pk:
                _,neg,cr,op,A,_n=dec(a)
                if cr and ((R[cr]==0)!=(neg=='!')): 
                    if op=='bnop' : pass
                    continue
                v=lambda z:R[z] if z in R else int(z,0)&M
                sx=lambda z:v(z)-(1<<32) if v(z)>>31 else v(z)
                def ea(z,sz,rd):
                    m=re.match(r'\*(\+\+|--|\+|-)?(\w+)(\+\+|--)?(?:([\[(])(-?\w+)[\])])?$',z); pre,b,post,br_,off=m.groups()
                    o=0
                    if off is not None: o=(R[off] if off in R else int(off))
                    if br_=='[' : o*=sz
                    if off is None and (pre in('++','--') or post): o=sz
                    if post: 
                        x=R[b]; out.append((b,(x+(o if post=='++' else -o))&M)); return x
                    x=(R[b]+(-o if pre in('-','--') else o))&M
                    if pre in('++','--'): out.append((b,x))
                    return x
                if op=='nop': adv=max(adv,int(A[0]) if A else 1)
                elif op in('b','bnop'):
                    t=v(A[0]); brs.append((cyc+6,t,a,A[0]=='b3' or A[0]=='a3' or A[0] in R)); 
                    if op=='bnop': adv=max(adv,1+int(A[1]))
                elif op=='callp':
                    out.append((A[1],nx)); brs.append((cyc+6,v(A[0]),a,False)); adv=6
                elif op=='addkpc': out.append((A[1],v(A[0]))); adv=max(adv,1+int(A[2]))
                elif op in('ldw','ldh','ldhu','ldb','ldbu','ldnw'):
                    sz={'w':4,'h':2,'b':1}[op.replace('ldn','ld')[2]]; ad=ea(A[0],sz,1)
                    x=s.ld(ad,sz) if op!='ldnw' else sum(s.rb(ad+i)<<8*i for i in range(4))
                    if op in('ldh','ldb') and x>>(8*sz-1): x|=M^((1<<8*sz)-1)
                    pend.append((cyc+5,A[1],x))
                elif op in('lddw','ldndw'):
                    ad=ea(A[0],8,1); h,l=A[1].split(':'); pend.append((cyc+5,l,s.ld(ad,4) if op=='lddw' else sum(s.rb(ad+i)<<8*i for i in range(4)))); pend.append((cyc+5,h,sum(s.rb(ad+4+i)<<8*i for i in range(4))))
                elif op in('stw','sth','stb','stnw'):
                    sz={'w':4,'h':2,'b':1}[op.replace('stn','st')[2]]; mw.append((ea(A[1],sz,0),R[A[0]],sz))
                elif op in('stdw','stndw'):
                    h,l=A[0].split(':'); mw.append((ea(A[1],8,0),R[l]|R[h]<<32,8))
                elif op=='mpyli':
                    x=v(A[0])&0xffff; x=x-65536 if x>>15 else x; r=x*sx(A[1]); h,l=A[2].split(':'); pend.append((cyc+4,l,r&M)); pend.append((cyc+4,h,r>>32&M))
                elif op in('mpysp','addsp','subsp'):
                    x,y=bf(v(A[0])),bf(v(A[1])); pend.append((cyc+4,A[2],fb(x*y if op=='mpysp' else x+y if op=='addsp' else x-y)))
                elif op=='intspu': pend.append((cyc+4,A[1],fb(float(v(A[0])))))
                elif op in('spdp','subdp','adddp','mpydp','mpyspdp','dpsp'):
                    # as in the manual: lower half read in the first cycle, upper half in the second
                    dp.append((op,A,[R[z.split(':')[1]] if ':' in z else v(z) for z in A[:-1]]))
                elif op=='intsp': pend.append((cyc+4,A[1],fb(float(sx(A[0])))))
                elif op=='sptrunc': pend.append((cyc+4,A[1],int(bf(v(A[0])))&M))
                elif op in('abssp','cmpgtsp','cmpltsp'):
                    x=bf(v(A[0])); out.append((A[-1],v(A[0])&0x7fffffff if op=='abssp' else int(x>bf(v(A[1])) if op=='cmpgtsp' else x<bf(v(A[1])))))
                elif op=='rcpsp':
                    x=bf(v(A[0])); m_,e_=math.frexp(1/x); out.append((A[-1],fb(math.ldexp(math.floor(m_*512)/512,e_))))
                elif op=='mpy':
                    f=lambda q:(v(q)&0xffff)-(65536 if v(q)>>15&1 else 0); pend.append((cyc+2,A[2],f(A[0])*f(A[1])&M))
                else:
                    d=A[-1]
                    if op=='mvc':
                        if A[1]=='tscl': continue
                        s.tsc=(s.tsc+s.tstep(s))&M; r=s.tsc
                    elif op=='mvk' or op=='mv': r=v(A[0])
                    elif op=='mvkh': r=R[d]&0xffff|int(A[0],0)&0xffff0000
                    elif op=='add': r=v(A[0])+v(A[1])
                    elif op=='sub': r=v(A[0])-v(A[1])
                    elif op=='addk': r=R[d]+v(A[0])
                    elif op in('addaw','subaw','addah','addad'): r=v(A[0])+{'addaw':4,'subaw':-4,'addah':2,'addad':8}[op]*v(A[1])
                    elif op=='and': r=v(A[0])&v(A[1])
                    elif op=='lmbd':
                        x=v(A[1]); assert A[0]=='1'; r=32-x.bit_length()
                    elif op=='andn': r=v(A[0])&~v(A[1])
                    elif op=='or': r=v(A[0])|v(A[1])
                    elif op=='xor': r=v(A[0])^v(A[1])
                    elif op=='shl': r=v(A[0])<<(v(A[1])&63)
                    elif op=='shru': r=v(A[0])>>(v(A[1])&63)
                    elif op=='shr': r=sx(A[0])>>(v(A[1])&63)
                    elif op=='extu': r=(v(A[0])<<int(A[1])&M)>>int(A[2])
                    elif op=='ext':
                        r=v(A[0])<<int(A[1])&M; r=(r-(1<<32) if r>>31 else r)>>int(A[2])
                    elif op=='set': r=v(A[0])|sum(1<<i for i in range(int(A[1]),int(A[2])+1))
                    elif op=='cmpeq': r=v(A[0])==v(A[1])
                    elif op=='cmpgt': r=sx(A[0])>sx(A[1])
                    elif op=='cmplt': r=sx(A[0])<sx(A[1])
                    elif op=='cmpgtu': r=v(A[0])>v(A[1])
                    elif op=='cmpltu': r=v(A[0])<v(A[1])
                    else: raise Exception(hex(a)+' '+P[a][0])
                    out.append((d,int(r)&M))
            if any(dec(a)[3].startswith('ld') and (a&~31) in PROT for a in pk): adv=max(adv,5)
            for ad,x,sz in mw: 
                assert sz==8 or ad%sz==0,(hex(pc),hex(ad)); s.st(ad,x,sz)
                if not 0xc06f0000<=ad<0xc0700100:
                    for i in range(sz): s.writes[ad+i]=x>>8*i&255
            for d,x in out: R[d]=x
            for op,A,lo_ in dp:
                X=[]
                for z,q in zip(A[:-1],lo_):
                    if ':' in z:
                        h=z.split(':')[0]; hv=R[h]
                        for p in pend:
                            if p[1]==h and p[0]<=cyc+1: hv=p[2]
                        X.append(struct.unpack('<d',struct.pack('<II',q,hv))[0])
                    else: X.append(bf(q))
                y=X[0] if op in('spdp','dpsp') else X[0]-X[1] if op=='subdp' else X[0]+X[1] if op=='adddp' else X[0]*X[1]
                dl={'spdp':2,'subdp':7,'adddp':7,'mpydp':10,'mpyspdp':7,'dpsp':4}[op]
                if op=='dpsp': pend.append((cyc+dl,A[-1],fb(y)))
                else:
                    h,l=A[-1].split(':'); q=struct.unpack('<II',struct.pack('<d',y)); pend.append((cyc+dl-1,l,q[0])); pend.append((cyc+dl,h,q[1]))
            s.minsp=min(s.minsp,R['b15'])
            # multi-cycle NOPs end with the branch
            end=cyc+adv
            if brs: end=min(end,max(cyc+1,min(b[0] for b in brs)))
            cyc=end; pc=nx; s.cyc=cyc; s.steps=getattr(s,'steps',0)+len(pk)
        raise Exception('kein Ende')
    exits=(); irq=None
    def clob(s):
        for i in list(range(0,10))+list(range(16,32)):
            s.R['a%d'%i]=0x5a5a0000+i; s.R['b%d'%i]=0xa5a50000+i if i!=3 else s.R['b3']
