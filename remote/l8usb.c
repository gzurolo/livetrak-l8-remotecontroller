// Small bridge to the L-8 (needs the custom firmware). Line by line over stdin/stdout:
//  "r <address hex> <length>"  reads mixer memory, answer "d <hex>"
//  "s <wIndex> <wValue>"       sends a command, answer "k <accepted> <executed>"
//  Error: "e <text>". Device gone: "e weg"
#include <IOKit/IOKitLib.h>
#include <IOKit/IOCFPlugIn.h>
#include <IOKit/usb/IOUSBLib.h>
#include <stdio.h>
#include <string.h>
static IOUSBDeviceInterface320 **dev;
static int offen;
static void zu(void){ if(dev){ if(offen)(*dev)->USBDeviceClose(dev); (*dev)->Release(dev);} dev=NULL; offen=0; }
static int auf(void){
  io_iterator_t it; io_service_t s; int gefunden=0;
  if(IOServiceGetMatchingServices(kIOMainPortDefault,IOServiceMatching("IOUSBHostDevice"),&it)) return 0;
  while((s=IOIteratorNext(it))){
    char n[128]=""; CFTypeRef p=IORegistryEntryCreateCFProperty(s,CFSTR("USB Product Name"),kCFAllocatorDefault,0);
    if(p){ if(CFGetTypeID(p)==CFStringGetTypeID()) CFStringGetCString(p,n,sizeof n,kCFStringEncodingUTF8); CFRelease(p); }
    if(!gefunden && !strcmp(n,"L-8")){
      IOCFPlugInInterface **pl=NULL; SInt32 sc;
      if(!IOCreatePlugInInterfaceForService(s,kIOUSBDeviceUserClientTypeID,kIOCFPlugInInterfaceID,&pl,&sc)&&pl){
        (*pl)->QueryInterface(pl,CFUUIDGetUUIDBytes(kIOUSBDeviceInterfaceID320),(LPVOID*)&dev); (*pl)->Release(pl);
        if(dev) gefunden=1;
      }
    }
    IOObjectRelease(s);
  }
  IOObjectRelease(it); return gefunden;
}
static IOReturn frage(int req,int val,int idx,int len,unsigned char*b,int*got){
  if(!dev && !auf()) return kIOReturnNoDevice;
  IOReturn r=0;
  for(int v=0;v<2;v++){
    IOUSBDevRequestTO q={.bmRequestType=0xC0,.bRequest=req,.wValue=val,.wIndex=idx,.wLength=len,.pData=b,.noDataTimeout=500,.completionTimeout=1000};
    r=(*dev)->DeviceRequestTO(dev,&q); *got=q.wLenDone;
    if(r==kIOReturnNotOpen && !offen){ r=(*dev)->USBDeviceOpen(dev); if(r) return r; offen=1; continue; }
    break;
  }
  if(r==kIOReturnNoDevice||r==kIOReturnNotAttached||r==kIOReturnNotResponding||r==kIOReturnAborted) zu();
  return r;
}
static unsigned le(unsigned char*b){ return b[0]|b[1]<<8|b[2]<<16|(unsigned)b[3]<<24; }
int main(void){
  char z[128]; unsigned char b[64]; unsigned a,c; int g; setvbuf(stdout,NULL,_IOLBF,0);
  while(fgets(z,sizeof z,stdin)){
    IOReturn r; g=0;
    if(sscanf(z,"r %x %u",&a,&c)==2 && c>=1 && c<=63 && ((a>=0xC0400000 && a<=0xC0800000-c) || (a>=0xC0810000 && a<=0xC0820000-c))){ // second range from version 1.48 on: internal memory with MONITOR OUT
      r=frage(0x4C,a&0xffff,(a>>16)-0xC040,c,b,&g);
      if(!r && g==(int)c){ printf("d "); for(unsigned i=0;i<c;i++) printf("%02x",b[i]); puts(""); continue; }
    } else if(sscanf(z,"s %u %u",&a,&c)==2 && a<=0xffff && c<=0xffff){
      r=frage(0x4D,c,a,12,b,&g);
      if(!r && g==12 && le(b+8)==0x3252384c){ printf("k %u %u\n",le(b),le(b+4)); continue; }
    } else { puts("e unbekannt"); continue; }
    if(r==kIOReturnNoDevice||r==kIOReturnNotAttached) puts("e weg"); else printf("e %08x %d\n",r,g);
  }
  zu(); return 0;
}
