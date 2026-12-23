// Spectrum of the L-8 channels for the EQ view. Listens to the USB audio of the L-8 (before low cut and EQ), only calculates levels per band, stores nothing.
//  stdin:  "k 0 6"  wanted channels 0-7, empty = none.   End of input ends the program.
//  stdout: "s <channel> <sample rate> <121 levels in dB, 20 Hz to 20 kHz in 1/12 octaves>"  or  "e weg|recht|rate|stumm" (gone, no permission, sample rate, silent)
#import <AVFoundation/AVFoundation.h>
#include <CoreAudio/CoreAudio.h>
#include <Accelerate/Accelerate.h>
#include <stdatomic.h>
#define RING 32768
#define MAXK 12
#define NB 121
static float ring[MAXK][RING]; static _Atomic unsigned long long pos; static int platz[8][2]; static _Atomic unsigned maske;
static AudioObjectID ger; static AudioDeviceIOProcID proc; static double rate; static unsigned long long letzte; static int still, erlaubt; static char meldung[16];
typedef struct { int n, lg; float von, bis; float *fen; FFTSetup fs; double nz; } Stufe; // long windows for low, short ones for high tones
static Stufe st[3]={{16384,14,0,250},{4096,12,250,2000},{2048,11,2000,1e9}};
static void sag(const char*m){ if(strcmp(m,meldung)){ strlcpy(meldung,m,sizeof meldung); if(*m) printf("e %s\n",m); } }
static AudioObjectPropertyAddress adr(int sel,int sc,int el){ return (AudioObjectPropertyAddress){sel,sc,el}; }
static int text(AudioObjectID o,int sel,int sc,int el,char*b,int n){ CFStringRef s=NULL; UInt32 z=sizeof s; b[0]=0; AudioObjectPropertyAddress a=adr(sel,sc,el);
  if(AudioObjectGetPropertyData(o,&a,0,NULL,&z,&s)||!s) return 0; CFStringGetCString(s,b,n,kCFStringEncodingUTF8); CFRelease(s); return 1; }
static int kanaele(AudioObjectID o){ AudioObjectPropertyAddress a=adr(kAudioDevicePropertyStreamConfiguration,kAudioObjectPropertyScopeInput,0); UInt32 z=0; int k=0;
  if(AudioObjectGetPropertyDataSize(o,&a,0,NULL,&z)||!z) return 0; AudioBufferList*l=malloc(z); if(!AudioObjectGetPropertyData(o,&a,0,NULL,&z,l)) for(UInt32 i=0;i<l->mNumberBuffers;i++) k+=l->mBuffers[i].mNumberChannels; free(l); return k; }
static AudioObjectID suche(void){ AudioObjectPropertyAddress a=adr(kAudioHardwarePropertyDevices,kAudioObjectPropertyScopeGlobal,0); UInt32 z=0; AudioObjectID d[128],r=0; char n[128];
  if(AudioObjectGetPropertyDataSize(kAudioObjectSystemObject,&a,0,NULL,&z)) return 0; if(z>sizeof d) z=sizeof d; if(AudioObjectGetPropertyData(kAudioObjectSystemObject,&a,0,NULL,&z,d)) return 0;
  for(UInt32 i=0;i<z/4&&!r;i++) if(text(d[i],kAudioObjectPropertyName,kAudioObjectPropertyScopeGlobal,0,n,sizeof n)&&strstr(n,"L-8")&&kanaele(d[i])>=12) r=d[i]; return r; }
// Order according to the manual: master L, R, 1 to 6, 7 L, 7 R, 8 L, 8 R. The names given by the driver take precedence.
static void ordne(AudioObjectID o){ for(int k=0;k<8;k++){ platz[k][0]=k<6?2+k:8+2*(k-6); platz[k][1]=k<6?-1:9+2*(k-6); }
  for(int i=0;i<MAXK;i++){ char n[64]; int k; char s=0; if(!text(o,kAudioObjectPropertyElementName,kAudioObjectPropertyScopeInput,i+1,n,sizeof n)) continue;
    if(sscanf(n,"In %d %c",&k,&s)>=1&&k>=1&&k<=8) platz[k-1][s=='R']=i; } }
static double holrate(AudioObjectID o){ Float64 r=0; UInt32 z=sizeof r; AudioObjectPropertyAddress a=adr(kAudioDevicePropertyNominalSampleRate,kAudioObjectPropertyScopeGlobal,0); AudioObjectGetPropertyData(o,&a,0,NULL,&z,&r); return r; }
static OSStatus ein(AudioObjectID o,const AudioTimeStamp*t,const AudioBufferList*l,const AudioTimeStamp*t2,AudioBufferList*aus,const AudioTimeStamp*t3,void*x){
  unsigned long long p=atomic_load_explicit(&pos,memory_order_relaxed); UInt32 n=0; int k=0;
  for(UInt32 i=0;i<l->mNumberBuffers;i++){ int c=l->mBuffers[i].mNumberChannels; const float*d=l->mBuffers[i].mData; if(!c) continue; UInt32 m=l->mBuffers[i].mDataByteSize/4/c; if(!i) n=m; if(m<n) n=m;
    for(int j=0;j<c;j++,k++) if(k<MAXK) for(UInt32 q=0;q<m;q++) ring[k][(p+q)%RING]=d?d[q*c+j]:0; }
  atomic_store_explicit(&pos,p+n,memory_order_release); return 0; }
static void aus(void){ if(proc){ AudioDeviceStop(ger,proc); AudioDeviceDestroyIOProcID(ger,proc); proc=NULL; } ger=0; }
static void an(void){ ger=suche(); if(!ger){ sag("weg"); return; } rate=holrate(ger); if(rate>50000){ sag("rate"); ger=0; return; } ordne(ger); memset(ring,0,sizeof ring); atomic_store(&pos,0); letzte=0; still=0;
  if(AudioDeviceCreateIOProcID(ger,ein,NULL,&proc)){ proc=NULL; ger=0; sag("weg"); return; }
  // Only listen: the outputs of the device stay unused
  AudioObjectPropertyAddress a=adr(kAudioDevicePropertyIOProcStreamUsage,kAudioObjectPropertyScopeOutput,0); UInt32 z=0;
  if(!AudioObjectGetPropertyDataSize(ger,&a,0,NULL,&z)&&z){ AudioHardwareIOProcStreamUsage*u=calloc(1,z); u->mIOProc=(void*)proc; if(!AudioObjectGetPropertyData(ger,&a,0,NULL,&z,u)){ for(UInt32 i=0;i<u->mNumberStreams;i++) u->mStreamIsOn[i]=0; AudioObjectSetPropertyData(ger,&a,0,NULL,z,u); } free(u); }
  if(AudioDeviceStart(ger,proc)){ aus(); sag("weg"); } }
static void vorbereiten(void){ for(int s=0;s<3;s++){ Stufe*q=&st[s]; q->fen=malloc(4*q->n); vDSP_hann_window(q->fen,q->n,0); double z=0; for(int i=0;i<q->n;i++) z+=q->fen[i]*q->fen[i]; q->nz=z; q->fs=vDSP_create_fftsetup(q->lg,0); } }
// Power per band: sum over 1/6 octave around each frequency, pink noise gives a level line
static void spektrum(const int*pl,unsigned long long p,double fs,float*db){ static float x[16384],re[8192],im[8192]; static double sum[8194]; double pw[NB]={0}; int nk=pl[1]>=0?2:1;
  for(int c=0;c<nk;c++) for(int s=0;s<3;s++){ Stufe*q=&st[s]; int n=q->n,h=n/2; for(int i=0;i<n;i++) x[i]=ring[pl[c]][(p-n+i)%RING]*q->fen[i];
    DSPSplitComplex z={re,im}; vDSP_ctoz((DSPComplex*)x,2,&z,1,h); vDSP_fft_zrip(q->fs,&z,1,q->lg,FFT_FORWARD); im[0]=0; sum[0]=0; // zrip returns twice the value
    for(int i=0;i<h;i++) sum[i+1]=sum[i]+(i?(re[i]*(double)re[i]+im[i]*(double)im[i])/4:0); double f0=fs/n,g=4/(q->nz*n); // a full-scale sine gives 0 dB
    for(int b=0;b<NB;b++){ double f=20*pow(2,b/12.); if(f<q->von||f>=q->bis) continue; double a=f*pow(2,-1/12.)/f0+.5,e=f*pow(2,1/12.)/f0+.5; if(e>h) e=h; if(a>e) a=e; int ia=a,ie=e;
      double sa=sum[ia]+(ia<h?(a-ia)*(sum[ia+1]-sum[ia]):0),se=sum[ie]+(ie<h?(e-ie)*(sum[ie+1]-sum[ie]):0); pw[b]+=(se-sa)*g/nk; } }
  for(int b=0;b<NB;b++) db[b]=pw[b]<1e-13?-130:10*log10(pw[b]); }
static void gib(int k,double fs,const float*db){ char z[1024]; int o=snprintf(z,sizeof z,"s %d %d",k,(int)fs); for(int b=0;b<NB;b++) o+=snprintf(z+o,sizeof z-o," %d",(int)lround(db[b])); puts(z); }
static void takt(void){ static int zahl; unsigned m=atomic_load(&maske); zahl++;
  if(!m){ if(proc) aus(); meldung[0]=0; return; }
  if(erlaubt<1){ if(erlaubt<0) sag("recht"); return; }
  if(!proc){ if(zahl%30==1||!meldung[0]) an(); return; }
  if(zahl%30==0&&(holrate(ger)!=rate)){ aus(); return; }
  unsigned long long p=atomic_load_explicit(&pos,memory_order_acquire); if(p==letzte){ if(++still>60){ aus(); sag("weg"); } return; } still=0; letzte=p; if(p<16384) return;
  int leer=1; for(int k=0;k<MAXK&&leer;k++) for(int i=1;i<=2048;i++) if(ring[k][(p-i)%RING]!=0){ leer=0; break; }
  if(leer) sag("stumm"); else meldung[0]=0;
  float db[NB]; for(int k=0;k<8;k++) if(m>>k&1){ spektrum(platz[k],p,rate,db); gib(k,rate,db); } }
int main(int c,char**v){ setvbuf(stdout,NULL,_IOLBF,0); vorbereiten();
  if(c>1&&!strcmp(v[1],"--test")){ // self-test without an audio device: sine <Hz> <dB> or "rosa" (pink noise)
    double fs=48000; int pl[2]={0,-1}; if(!strcmp(v[2],"rosa")){ double b[7]={0}; srand48(1); double mit[NB]={0}; float db[NB]; for(int r=0;r<200;r++){ for(int i=0;i<RING;i++){ double w=drand48()*2-1; b[0]=.99886*b[0]+w*.0555179; b[1]=.99332*b[1]+w*.0750759; b[2]=.969*b[2]+w*.153852; b[3]=.8665*b[3]+w*.3104856; b[4]=.55*b[4]+w*.5329522; b[5]=-.7616*b[5]-w*.016898; ring[0][i]=.05*(b[0]+b[1]+b[2]+b[3]+b[4]+b[5]+b[6]+w*.5362); b[6]=w*.115926; } spektrum(pl,RING,fs,db); for(int q=0;q<NB;q++) mit[q]+=pow(10,db[q]/10); } for(int q=0;q<NB;q++) db[q]=10*log10(mit[q]/200); gib(0,fs,db); }
    else { double f=atof(v[2]),a=pow(10,atof(v[3])/20); for(int i=0;i<RING;i++) ring[0][i]=a*sin(2*M_PI*f*i/fs); float db[NB]; spektrum(pl,RING,fs,db); gib(0,fs,db); } return 0; }
  switch([AVCaptureDevice authorizationStatusForMediaType:AVMediaTypeAudio]){ case AVAuthorizationStatusAuthorized: erlaubt=1; break; case AVAuthorizationStatusNotDetermined: erlaubt=0;
      [AVCaptureDevice requestAccessForMediaType:AVMediaTypeAudio completionHandler:^(BOOL j){ dispatch_async(dispatch_get_main_queue(),^{ erlaubt=j?1:-1; }); }]; printf("e frage\n"); break; default: erlaubt=-1; }
  dispatch_async(dispatch_get_global_queue(0,0),^{ char z[128]; while(fgets(z,sizeof z,stdin)) if(z[0]=='k'){ unsigned m=0; for(char*q=z+1;*q;q++) if(*q>='0'&&*q<='7') m|=1u<<(*q-'0'); atomic_store(&maske,m); }
    dispatch_async(dispatch_get_main_queue(),^{ aus(); exit(0); }); });
  dispatch_source_t t=dispatch_source_create(DISPATCH_SOURCE_TYPE_TIMER,0,0,dispatch_get_main_queue()); dispatch_source_set_timer(t,DISPATCH_TIME_NOW,NSEC_PER_SEC/30,NSEC_PER_MSEC); dispatch_source_set_event_handler(t,^{ takt(); }); dispatch_resume(t); dispatch_main(); }
