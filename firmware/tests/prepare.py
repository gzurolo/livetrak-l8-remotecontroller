"""Prepares the simulator tests. They run the original code from YOUR OWN dump together with ours, so nothing of it is in this repository.

  1. ../src/build.sh                      (needs GNU Binutils for tic6x-elf, see ../README.md)
  2. python3 prepare.py DUMPFLASH.BIN     (writes work/, about 30 MB, never publish that folder)
  3. ./run.sh
"""
import os,pickle,re,shutil,subprocess,sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..'))
import l8patch
T=os.environ.get('TIC6X','tic6x-elf-'); AS=os.environ.get('TIC6X_AS',T+'as'); OBJDUMP=os.environ.get('TIC6X_OBJDUMP',T+'objdump')
if len(sys.argv)!=2: sys.exit(__doc__)
W=os.path.join(HERE,'work'); os.makedirs(W,exist_ok=True); p=lambda n:os.path.join(W,n)
main=l8patch.read_dump(sys.argv[1])[0xc0000:0x2c0000]
open(p('main_raw.bin'),'wb').write(l8patch.patched(main)); open(p('main.text'),'wb').write(main[0x10990:0x10990+0xcf6a0])
open(p('main.s'),'w').write('.text\n.incbin "main.text"\n')
subprocess.run([AS,'-march=c674x','-mlittle-endian','main.s','-o','main.o'],cwd=W,check=True)
with open(p('main.asm'),'w') as f: subprocess.run([OBJDUMP,'-d','--adjust-vma=0xc043d140','main.o'],cwd=W,stdout=f,check=True)
L=[x.split('\t') for x in open(p('main.asm')).read().split('\n') if re.match(r'c0[0-9a-f]{6}:\t',x)]
s=[(int(x[0][:-1],16),re.sub(r' \|\| nop 5$','',' '.join(x[2:]))) for x in L if 'fetch packet' not in x[-1]]
pickle.dump(s,open(p('listing.pkl'),'wb'))
for n in os.listdir(os.path.join(HERE,'..','src','build')): shutil.copy(os.path.join(HERE,'..','src','build',n),W)
shutil.copy(os.path.join(HERE,'..','src','h.ld'),W)
print('ready,',len(s),'instructions')
