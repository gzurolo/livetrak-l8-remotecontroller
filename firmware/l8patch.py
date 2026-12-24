#!/usr/bin/env python3
"""Builds the custom firmware 1.50 for the LiveTrak L-8 from a flash dump of YOUR OWN mixer.

  python3 l8patch.py check DUMPFLASH.BIN      only checks whether your mixer matches, writes nothing
  python3 l8patch.py build DUMPFLASH.BIN      writes the custom firmware and a rescue file with your original

This repository contains no firmware from Zoom. The tool reads the original program from your dump, puts our code
into it and refuses every dump that is not byte for byte the one tested version. There is no switch to skip that check.
Neither file it writes contains the boot part. Read ../README.md before you flash anything. At your own risk.
"""
import argparse,hashlib,json,os,struct,sys

HERE=os.path.dirname(os.path.abspath(__file__))
PARTS=[('BOOT',0x000000,0x0c0000,'1.10'),('MAIN',0x0c0000,0x200000,'1.30'),('PANEL',0x2c0000,0x010000,'1.00'),('SOUND',0x2d0000,0x520000,'1.00')]
SIZE=0x7f0000
DUMP_SHA='f2c940c795194a085cde90563116636f3aa6222c528f0a2b2e551d41cb3b0438'      # whole dump: BOOT 1.10, MAIN 1.30, PANEL 1.00, SOUND 1.00
ORIGINAL_SHA='792f558e9a8a64cac9b9016e94e56baa8e588b3befcc981f38c00a3cf4c234ce'  # update file with the unchanged MAIN 1.30
CUSTOM_SHA='8a60c84e111a6761e530ecac52c02cc39a69816b5b16a8d4ff053f91a35f4352'    # update file with version 1.50, as tested on the mixer
# Load address, length, offset in the MAIN part
SEGMENTS=[(0x80000000,0x90b0,0x10),(0xc043d140,0xcf6a0,0x10990),(0xc050c7e0,0x4b284,0xe003c)]
sha=lambda b:hashlib.sha256(b).hexdigest()
class Refused(Exception): pass

def printable(b): return ''.join(chr(c) if 32<=c<127 else '?' for c in b)

def read_dump(path):
    if os.path.isfile(path) and os.path.getsize(path)>SIZE+0x100000: raise Refused('This file is too large to be a flash dump.')
    with open(path,'rb') as f: d=f.read()
    if d[:7]==b'ZOOM L8': raise Refused('This is an update file, not a flash dump. The tool only accepts DUMPFLASH.BIN written by your own mixer.')
    if len(d)!=SIZE: raise Refused('A complete dump has exactly %d bytes, this file has %d. Please make the dump again.'%(SIZE,len(d)))
    if sha(d)==DUMP_SHA: return d
    lines=['This dump does not match the only version this firmware was made for. Nothing was written.','','  part    needed   found']
    for n,o,l,v in PARTS: lines.append('  %-6s  %-7s  %s'%(n,v,printable(d[o+l-4:o+l])))
    main=printable(d[0x2bfffc:0x2c0000])
    if main[:3] in ('1.4','1.5'): lines+=['','The mixer already runs a custom firmware. Use the dump you made before you flashed it.']
    elif all(printable(d[o+l-4:o+l])==v for _,o,l,v in PARTS): lines+=['','The version numbers match but the content does not. The dump may be damaged, or your mixer has different software. Make a new dump and compare.']
    else: lines+=['','Do not try to get around this. Firmware for other versions could leave the mixer unusable.']
    raise Refused('\n'.join(lines))

def update_file(main):
    """Wraps a MAIN part the way the mixer's updater expects it: 256 byte header with name, length and byte sum."""
    size=struct.unpack_from('<I',main,len(main)-16)[0]
    h=b'ZOOM L8 DSP MAIN'.ljust(32)+struct.pack('<I',size)
    return h.ljust(252)+struct.pack('>I',sum(main[:size])&0xffffffff)+main

def offset(address,length):
    for a,l,o in SEGMENTS:
        if a<=address and address+length<=a+l: return o+address-a
    raise Refused('Address %08x is outside the program.'%address)

def patched(main):
    with open(os.path.join(HERE,'patch-1.50.json'),encoding='utf-8') as f: p=json.load(f)
    new=bytearray(main); hx=lambda s:int(s,16)
    for w in p['writes']:
        data=bytes.fromhex(w['data']); o=offset(hx(w['address']),len(data)); new[o:o+len(data)]=data
    for b in p['branches']:
        a=hx(b['address']); o=offset(a,4); w=struct.unpack_from('<I',new,o)[0]; pc=a&~31
        k=(w>>7)&0x1fffff; k-=(k>>20)<<21
        if pc+4*k!=hx(b['old_target']): raise Refused('Unexpected jump at %08x.'%a)
        struct.pack_into('<I',new,o,(w&~(0x1fffff<<7))|(((hx(b['new_target'])-pc>>2)&0x1fffff)<<7))
    for q in p['pointers']: struct.pack_into('<I',new,offset(hx(q['address']),4),hx(q['target']))
    new[-4:]=p['version'].encode()
    return bytes(new)

def cksm(dump,main): return '%04X'%(sum(dump[:0xc0000]+main+dump[0x2c0000:])&0xffff)

def save(folder,data):
    os.makedirs(folder,exist_ok=True); path=os.path.join(folder,'L8MAIN.BIN')
    with open(path+'.tmp','wb') as f: f.write(data); f.flush(); os.fsync(f.fileno())
    with open(path+'.tmp','rb') as f: ok=f.read()==data
    if not ok: os.remove(path+'.tmp'); raise Refused('The file could not be written correctly.')
    os.replace(path+'.tmp',path); return path

def main():
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('command',choices=['check','build']); ap.add_argument('dump',help='DUMPFLASH.BIN from your own mixer')
    ap.add_argument('--out',default='l8-firmware-out',help='output folder (default: %(default)s)')
    a=ap.parse_args()
    dump=read_dump(a.dump); original=dump[0xc0000:0x2c0000]
    print('The dump matches: BOOT 1.10, MAIN 1.30, PANEL 1.00, SOUND 1.00.')
    if a.command=='check': print('This is the version the custom firmware was made for. Nothing was written.'); return
    new=patched(original); fo,fn=update_file(original),update_file(new)
    if sha(fo)!=ORIGINAL_SHA or sha(fn)!=CUSTOM_SHA: raise Refused('The result is not the tested file. Nothing was written. Please download the repository again.')
    print('\nThis firmware is unofficial. Flashing it can make the mixer unusable, and nobody but you is liable for that.')
    print('It was tested on one single mixer. Recovery from a broken main program has never been tested.')
    try: yes=input('Type "at my own risk" to write the files: ').strip().lower()
    except EOFError: yes=''
    if yes!='at my own risk': raise Refused('Not confirmed. Nothing was written.')
    r=save(os.path.join(a.out,'original-1.30'),fo); c=save(os.path.join(a.out,'custom-1.50'),fn)
    print('\nRescue file with your original:  %s\n  the update screen shows  -> 1.30     FLASH CHECK afterwards  Cksm %s'%(r,cksm(dump,original)))
    print('Custom firmware:                 %s\n  the update screen shows  1.30 -> 1.50  FLASH CHECK afterwards  Cksm %s'%(c,cksm(dump,new)))
    print('\nKeep the dump and the rescue file in a second place. Do not share these files, they contain software owned by Zoom.')

if __name__=='__main__':
    try: main()
    except (Refused,OSError) as e: print('\n'+str(e),file=sys.stderr); sys.exit(1)
