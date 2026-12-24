"""Turns our assembled code into ../patch-1.50.json.

The patch holds three kinds of changes and nothing copied from the original program:
  writes    our own code and data, with the address where it goes (all in routines that are never called, plus padding)
  branches  existing jump instructions that get a new target; the tool changes only the target bits in the user's own file
  pointers  table entries that get a new address
"""
import json,re,struct
HERE='build/'
sym={l.split()[-1]:int(l.split()[0],16) for l in open(HERE+'h.sym') if re.match('[0-9a-f]{8} ',l)}
raw=lambda n:open(HERE+n+'.bin','rb').read()
# section: (first address, end of the unused routine)
PL={'text':(0xc04ba7c0,0xc04bac20),'lc':(0xc04e2100,0xc04e2200),'taste':(0xc04a4560,0xc04a4640),'efx':(0xc04a9080,0xc04a9160),'sprung':(0xc0484c00,0xc0484d20),
 'wort':(0xc044d1e0,0xc044d300),'mess':(0xc044d300,0xc044d400),'anw':(0xc044ce00,0xc044cee0),'kein':(0xc04b2340,0xc04b2480),
 'komp':(0xc04dc3e0,0xc04dc740),'kstell':(0xc04a26c0,0xc04a2740),'kstell2':(0xc049cb20,0xc049cb80),'schutz':(0xc049ca80,0xc049cb20),
 'kdaten':(0xc04b1b80,0xc04b1d00),'neu':(0xc046a7a0,0xc046ab60),'text2':(0xc04811e0,0xc04813a0),'peq':(0xc04c6a60,0xc04c6cc0),'pvier':(0xc04c6cc0,0xc04c6e00),
 'psetz':(0xc0471740,0xc04718a0),'pzwei':(0xc04bb700,0xc04bb860),'pdrei':(0xc04502a0,0xc04503e0),'pdaten':(0xc04a4b80,0xc04a4de0),'prec':(0xc0484d80,0xc04850c0),
 'fein':(0xc044bba0,0xc044bf20),'fein2':(0xc04e1d60,0xc04e1f80),'fein4':(0xc04d0220,0xc04d0480),'feind':(0xc04e1f80,0xc04e2080)}
W=[]
def write(name,adr,data): W.append({'name':name,'address':'%08x'%adr,'data':data.hex()})
for n,(lo,hi) in PL.items():
    code=raw(n); code+=b'\0'*(-len(code)%32); assert len(code)<=hi-lo,(n,len(code),hi-lo)
    for i in range(0x1c,len(code),32): assert struct.unpack_from('<I',code,i)[0]>>28!=0xe,(n,hex(i))   # would be read as a fetch packet header
    write(n,lo,code)
# command ring: head, tail, id 'L8R2', build number 10 (= version 1.50), room for 8 commands, then tables
ring=struct.pack('<IIII',0,0,0x3252384c,10)+b'\0'*48+raw('tab'); assert 0xc04b19c0+len(ring)<=0xc04b1b80
write('ring',0xc04b19c0,ring)
write('haken',0x80005478,raw('haken')[24:32])      # entry into the audio calculation
write('bruecke',0x80008ff4,raw('bruecke')[20:32])  # bridge in padding bytes
branches=[('USB requests',0xc048b8a0,0xc048b8c4,0xc04ba7c0),('low cut default',0xc04ddd30,0xc048c344,sym['lcinit']),('apply all settings',0xc0481944,0xc04bf848,sym['laden7']),
 # Zoom clears the spare area of every scene at power-on and when a project is loaded, and when defaults are set
 ('scene check',0xc04ed8d0,0xc05051e0,sym['zpruef']),('scene defaults',0xc04ed674,0xc05051e0,sym['zneu'])]
pointers=[('main task',0xc055158c,sym['mainhook']),('idle loop',0xc05576e8,sym['leerlauf']),('audio block start',0xc0556008,sym['tonan']),('audio block end',0xc055600c,sym['tonaus']),('filter design',0xc05568c4,sym['eqhaken'])]
json.dump({'version':'1.50','base':'1.30','writes':W,
 'branches':[{'name':n,'address':'%08x'%a,'old_target':'%08x'%o,'new_target':'%08x'%t} for n,a,o,t in branches],
 'pointers':[{'name':n,'address':'%08x'%a,'target':'%08x'%t} for n,a,t in pointers]},open('../patch-1.50.json','w'),indent=1)
print('patch-1.50.json:',sum(len(w['data'])//2 for w in W),'bytes of our own code and data')
