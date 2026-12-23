from ktest import *
FS=48000
def neu(**k):
    q=Ref(); q.ak=1; s=q.st[0]; s[0]=1
    for a,v in k.items(): s[dict(T=1,S=2,mk=3,at=7,re=8)[a]]=f32(v)
    return q
LG=20*math.log10(2); db=lambda x:20*math.log10(max(x,1e-9))
def run(q,x):
    y=[]
    for i in range(0,len(x)-63,64):
        b=[[f32(v) for v in x[i:i+64]]]+[[0.]*64]*9; b=[list(z) for z in b]; q.block(b); y+=b[0]
    return y
sin=lambda f,a,n,p=0:[a*math.sin(2*math.pi*f*i/FS+p) for i in range(n)]
print('Curve, threshold -20 dB, 4:1, 1 kHz')
for lv in (-40,-26,-20,-14,-6,0):
    y=run(neu(),sin(1000,10**(lv/20),FS//2)); p=db(max(abs(v) for v in y[-4800:])); soll=lv if lv<=-23 else None if lv<-17 else -20+(lv+20)/4
    print(' in %4d out %6.2f expected %s'%(lv,p,soll))
def thd(y,f):
    n=FS//f*(len(y)//2//(FS//f)); z=y[-n:]; import cmath
    A=[abs(sum(v*cmath.exp(-2j*math.pi*f*k*i/FS) for i,v in enumerate(z)))*2/n for k in range(1,8)]; return 100*math.sqrt(sum(a*a for a in A[1:]))/A[0]
for f in (50,100,1000): print('Distortion at 14 dB above threshold',f,'Hz: %.2f %%'%thd(run(neu(),sin(f,10**(-6/20),FS)),f))
# level jump from -30 to 0 dB and back
x=sin(1000,10**(-30/20),9600)+sin(1000,1.,FS//2)+sin(1000,10**(-30/20),FS)
q=neu(); y=run(q,x); e=lambda i:db(max(abs(v) for v in y[i:i+48]))
print('Jump up, output after 1,5,10,20,50,200 ms:',[round(e(9600+48*t),1) for t in (0,4,9,19,49,199)]); a=9600+FS//2
print('Jump down, reduction after 10,100,200,500 ms:',[round(e(a+48*t)+30,1) for t in (9,99,199,499)])
# switching on and off while running: largest gain change from sample to sample
q=neu(); q.st[0][0]=0; q.st[0][3]=f32(12/LG); x=[.5]*FS; y=run(q,x[:6400]); q.st[0][0]=1; q.ak=1; y+=run(q,x[:19200]); q.st[0][0]=0; y+=run(q,x+x)
d=max(abs(db(y[i+1])-db(y[i])) for i in range(len(y)-1)); print('largest jump when switching %.3f dB, loudest spot %+.1f dB, exact at the end: %s, inactive: %s'%(d,max(map(db,y))-db(.5),y[-1]==.5,q.ak==0))
