"""Generates komp.s: compressor per channel, sits between EQ and mute (44.1/48 kHz only)."""
import struct,math
F=lambda x:'0x%08x'%struct.unpack('<I',struct.pack('<f',x))[0]
AUSK=F(1-math.exp(-1/6/120))   # fade-out when switching off: 120 ms
o=[]; w=lambda *l:o.extend(l)
def konst(r,v,u): w('\tmvkl .S%d %s,%s'%(u,v,r),'\tmvkh .S%d %s,%s'%(u,v,r))
# ---- entry in Zoom's EQ stage: replaces two instructions at 80005478, jumps via a bridge in unused padding
w('\t.section .haken,"ax"',*['\tnop 1']*6,'\tb .S1 bruecke','\tnop 5')   # only the last two words are inserted
w('\t.section .bruecke,"ax"','\t.globl bruecke',*['\tnop 1']*5,'bruecke:','\tmvkl .S2 komp,b31','\tmvkh .S2 komp,b31','\tbnop .S2 b31,5')
w('\t.section .kein,"ax"','\t.globl komp','komp:')
# only b4,b31,a0,b2 are free here: Zoom sets them again right afterwards
konst('b31','kaktiv',2)
w('\tldw .D2T2 *+b31(0),b2','\tnop 4','\t[!b2] b .S2 kzurueck','\tnop 5')
konst('b31','ksave',2)
PA=range(13); PB=[0]+list(range(2,15))+[15]   # a0-a25, b0/1, b4-b31; the rest is not used
for i in PA: w('\tstdw .D2T1 a%d:a%d,*+b31(%d)'%(2*i+1,2*i,8*i))
for i in PB: w('\tstdw .D2T2 b%d:b%d,*+b31(%d)'%(2*i+1,2*i,128+8*i))
w('\tb .S1 prechnen','\tnop 5')
RUECK=len(o)
w('\t.section .komp,"ax"','krechnen:')
w('\tmvkl .S2 kkonst,b4','\tmvkh .S2 kkonst,b4')
# constants into b5..b14 (b15 stays the stack)
for i in range(5): w('\tlddw .D2T2 *+b4(%d),b%d:b%d'%(8*i,7+2*i,6+2*i))
w('\tmvkl .S1 kstand,a12','\tmvkh .S1 kstand,a12','\taddk .S1 32,a10','\tmv .L1 a10,a13','\tmvk .S1 0,a11'
  )
w('\tmvkl .S2 knie,b28','\tmvkh .S2 knie,b28')
KN=[2.0**-23,0.3431,1.0,0.5,0.65647,0.34353,16.0,0.125,12.0,0.002]
K23,KC,EINS,HALB,P1,P2,SECHZ,ACHT,MAX,WINZ=['b%d'%i for i in range(6,16)]
WINZ='b5'   # b15 is not possible, load separately
w('\tldw .D2T2 *+b4(36),b5')
o=[x.replace('b15:b14','b15:b14') for x in o]
o[[i for i,x in enumerate(o) if 'b15:b14' in x and 'lddw' in x][0]]='\tldw .D2T2 *+b4(32),b14'
# ---- channel loop; a12 state, a13 buffer, a11 number, a15 something still active
w('kkanal:','\tldw .D2T2 *b28++(4),b9','\tldw .D2T2 *b28++(4),b21')   # knee: half width, 1/(4*width); a15 comes from prechnen
for r,off in (('a1',0),('a16',4),('a17',8),('a18',12),('a19',16),('a20',20),('b20',24),('b24',28),('b25',32)):
    w('\tldw .D1T%d *+a12(%d),%s'%(1 if r[0]=='a' else 2,off,r))
w('\tnop 4')
w('\t[!a1] mvk .S1 0,a17','\t[!a1] mvk .S1 0,a18','\t[!a1] mvkl .S2 %s,b25'%AUSK,'\t[!a1] mvkh .S2 %s,b25'%AUSK)
# off and faded out: skip
w('\tcmpgtsp .S1X a19,%s,a2'%WINZ,'\tcmpgtsp .S1X a20,%s,a0'%WINZ,'\tor .L1 a2,a0,a2','\tor .L1 a2,a1,a1')
w('\t[!a1] b .S1 kruhe','\t[a1] mvk .S1 1,a15','\tcmpgtu .L1 6,a11,a1','\txor .L1 1,a1,a14')
w('\tmv .L1 a13,a3','\tmvk .S2 8,b2')
w('kteil:','\tmv .L1 a3,a4','\tmvk .S1 0,a5','\tmv .L1 a14,a2')
# ---- peak over 8 samples, for channels 7/8 over both sides
w('kspitze:')
P=[(6,7),(8,9),(22,23),(24,25)]
for i,(l,h) in enumerate(P): w('\tlddw .D1T1 *+a4(%d),a%d:a%d'%(8*i,h,l))
w('\tnop 1')
for l,h in P:
    for r in(l,h): w('\tabssp .S1 a%d,a%d'%(r,r),'\tcmpgt .L1 a%d,a5,a0'%r,'\t[a0] mv .L1 a%d,a5'%r)
w('\t[a2] b .S1 kspitze','\tmvk .S1 0,a2','\taddk .S1 256,a4','\tnop 3')
# ---- level in octaves (log2)
w('\textu .S1 a5,9,9,a6','\tshru .S1 a5,23,a7','\taddk .S1 -127,a7','\tintsp .L1 a6,a6','\tintsp .L1 a7,a7','\tnop 2',
 '\tmpysp .M1X a6,%s,a6'%K23,'\tnop 3','\tsubsp .L1X %s,a6,a8'%EINS,'\tmpysp .M1X a6,%s,a9'%KC,'\taddsp .L1 a7,a6,a7','\tnop 2','\tmpysp .M1 a8,a9,a8','\tnop 3',
 '\taddsp .L1 a7,a8,a7','\tnop 3','\tsubsp .L1 a7,a16,a7','\tnop 3')
# soft knee, width adjustable per channel, 0 below, straight above
w('\taddsp .L1X a7,%s,a8'%HALB,'\tmpysp .M1 a7,a17,a9','\tcmpltsp .S1X a7,%s,a1'%HALB,'\tnop 1','\tmpysp .M1 a8,a8,a6','\tmvk .S1 0,a22','\tcmpltsp .S1 a8,a22,a2','\tnop 1','\tmpysp .M1 a6,a17,a6','\tnop 3','\tmpysp .M1X a6,b21,a6','\tnop 3',
 '\t[a1] mv .L1 a6,a9','\t[a2] mvk .S1 0,a9','\tcmpgtsp .S1X a9,%s,a1'%MAX,'\t[a1] mv .L1X %s,a9'%MAX)
# attack or release, smooth
w('\tcmpgtsp .S1 a9,a19,a1','\tsubsp .L1 a9,a19,a9','\tmv .L1X b25,a23','\t[a1] mv .L1X b24,a23','\tnop 1','\tmpysp .M1 a9,a23,a9','\tsubsp .L1 a18,a20,a6','\tnop 2','\taddsp .L1 a19,a9,a19','\tmpysp .M1X a6,b25,a6','\tnop 3','\taddsp .L1 a20,a6,a20','\tnop 3')
# 2 to the power of (makeup - reduction)
w('\tsubsp .L1 a20,a19,a6','\tnop 3','\taddsp .L1X a6,%s,a6'%SECHZ,'\tnop 3','\tsptrunc .L1 a6,a7','\tnop 3','\tintsp .L1 a7,a8','\taddk .S1 -16,a7','\tshl .S1 a7,23,a7','\tnop 1','\tsubsp .L1 a6,a8,a6','\tnop 3',
 '\tmpysp .M1X a6,%s,a8'%P2,'\tnop 3','\taddsp .L1X a8,%s,a8'%P1,'\tnop 3','\tmpysp .M1 a8,a6,a8','\tnop 3','\taddsp .L1X a8,%s,a8'%EINS,'\tnop 3','\tadd .L1 a8,a7,a8')
# eight even steps from the old to the new gain: b16..b23
w('\tmv .L2 b20,b29','\tsubsp .L2X a8,b29,b30','\tmv .L2X a8,b20','\tnop 2','\tmpysp .M2 b30,%s,b30'%ACHT,'\tnop 3','\taddsp .L2 b30,b30,b26','\taddsp .L2 b29,b30,b16','\tnop 2','\taddsp .L2 b29,b26,b17','\taddsp .L2 b16,b26,b18','\taddsp .L2 b26,b26,b27','\tnop 1','\taddsp .L2 b17,b26,b19','\tnop 1','\taddsp .L2 b16,b27,b0','\taddsp .L2 b17,b27,b1','\taddsp .L2 b18,b27,b22','\taddsp .L2 b19,b27,b23','\tnop 3')
G=['b16','b17','b18','b19','b0','b1','b22','b23']
w('\tmv .L1 a3,a4','\tmv .L1 a14,a2')
w('kstell:')
for i,(l,h) in enumerate(P): w('\tlddw .D1T1 *+a4(%d),a%d:a%d'%(8*i,h,l))
w('\tnop 1')
R=[r for p in P for r in p]
for i,r in enumerate(R): w('\tmpysp .M1X a%d,%s,a%d'%(r,G[i],r))
w('\tnop 1')
for i,(l,h) in enumerate(P): w('\tstdw .D1T1 a%d:a%d,*+a4(%d)'%(h,l,8*i))
w('\t[a2] b .S1 kstell','\tmvk .S1 0,a2','\taddk .S1 256,a4','\tnop 3')
w('\taddk .S1 32,a3','\tsub .L2 b2,1,b2','\t[b2] b .S1 kteil','\tnop 5')
w('kfertig:','\tstw .D1T1 a19,*+a12(16)','\tstw .D1T1 a20,*+a12(20)','\tstw .D1T2 b20,*+a12(24)',
 'kweiter:','\tcmpgtu .L1 6,a11,a1','\taddk .S1 256,a13','\t[!a1] addk .S1 256,a13','\tadd .L1 1,a11,a11','\tcmpgtu .L1 8,a11,a1','\taddk .S1 36,a12','\t[a1] b .S1 kkanal','\tnop 5')
w('\tb .S1 kende2','\tnop 5')
w('kruhe:','\tmvk .S1 0,a19','\tmvk .S1 0,a20','\tmv .L2 %s,b20'%EINS,'\tb .S1 kfertig','\tnop 5')
w('\t.section .kein,"ax"','kende2:')
konst('b31','kaktiv',2)
w('\tstw .D2T1 a15,*+b31(0)')
konst('b31','ksave',2)
for i in PA: w('\tlddw .D2T1 *+b31(%d),a%d:a%d'%(8*i,2*i+1,2*i))
for i in PB:
    w('\tlddw .D2T2 *+b31(%d),b%d:b%d'%(128+8*i,2*i+1,2*i))
w('\tnop 4')
w('kzurueck:')
konst('b4','0x80005480',2)
w('\tb .S2 b4','\tor .L2X 0,a9,b4','\tadd .L2X b9,a10,b31','\tnop 3')
# ---- op 16: slot = channel 0-7, extra 0 on/off, 1 threshold 0..-50 dB, 2 ratio, 3 makeup 0..12 dB, 4 attack, 5 release (16 steps each, table kzeit)
w('\t.section .kstell,"ax"','\t.globl kstelle','kstelle:','\tmvkl .S1 kgrenz,a3','\tmvkh .S1 kgrenz,a3','\tldbu .D1T1 *+a3[a12],a5')
w('\tmvkl .S1 kstand,a7','\tmvkh .S1 kstand,a7','\tmvk .S1 36,a6','\tmpy .M1 a11,a6,a6','\tcmpltu .L1 a13,a5,a1','\t[!a1] b .S2 b3','\tadd .L1 a7,a6,a7','\tmvkl .S1 kwerte,a8','\tmvkh .S1 kwerte,a8','\tcmpltu .L1 3,a12,a2','\tcmpeq .L1 0,a12,a1')
w('\t[a2] mvk .S1 7,a6','\t[a2] b .S1 ktempo','\tintsp .L1 a13,a9','\tldw .D1T1 *+a8[a12],a5','\tcmpeq .L1 2,a12,a2','\tnop 3')
w('\tmpysp .M1 a9,a5,a5','\taddaw .D1 a8,a13,a4','\tldw .D1T1 *+a4(24),a4','\tnop 4','\t[a2] mv .L1 a4,a5','\t[a1] mv .L1 a13,a5')
w('\tb .S1 kmelde','\tstw .D1T1 a5,*+a7[a12]','\tnop 4')
w('\t.section .kstell2,"ax"','ktempo:','\tmvkl .S1 kzeit,a4','\tmvkh .S1 kzeit,a4','\tshl .S1 a12,4,a5','\tadd .L1 a5,a13,a5','\tldw .D1T1 *+a4[a5],a5','\tadd .L1 3,a12,a6','\tnop 3','\tstw .D1T1 a5,*+a7[a6]')
w('kmelde:','\tmvkl .S1 kaktiv,a3','\tmvkh .S1 kaktiv,a3','\tmvk .S1 1,a5','\tmv .L1 a12,a1','\t[!a1] stw .D1T1 a5,*+a3(0)','\tmvk .S1 0,a5','\t[a1] b .S2 b3','\tnop 5','\tmv .L1 a13,a1','\t[a1] stw .D1T1 a5,*+a3(8)','\tb .S2 b3','\tnop 5')
# ---- protection: audio block takes longer than 7/8 of its time; four times in quick succession -> all compressors off
w('\t.section .schutz,"ax"','\t.globl schutz','schutz:','\tmvkl .S1 kaktiv,a5','\tmvkh .S1 kaktiv,a5','\tldw .D1T1 *+a5(0),a1','\tldw .D1T1 *+a5(4),a6','\tldw .D1T1 *+a3(4),a7','\tshl .S1 a4,3,a8','\tnop 3',
 '\tshl .S1 a7,3,a9','\tsub .L1 a9,a7,a9','\tcmpgtu .L1 a8,a9,a2','\tand .L1 a1,a2,a2','\tmv .L1 a6,a1','\t[a1] add .L1 -1,a6,a6','\t[a2] addk .S1 256,a6','\tmvk .S1 768,a0','\tcmpgtu .L1 a6,a0,a1','\t[a1] mvk .S1 0,a6','\tstw .D1T1 a6,*+a5(4)')
w('\t[!a1] b .S1 kende','\t[a1] mvk .S1 1,a0','\t[a1] stw .D1T1 a0,*+a5(8)','\tmvkl .S1 kstand,a6','\tmvkh .S1 kstand,a6','\tmvk .S1 0,a7','\tmvk .S1 8,a1')
w('\tmvkl .S1 prec,a8','\tmvkh .S1 prec,a8','kaus:','\tstw .D1T1 a7,*+a6(0)','\tstw .D1T1 a7,*+a8(0)','\tsub .L1 a1,1,a1','\taddk .S1 36,a6','\taddk .S1 104,a8','\t[a1] b .S1 kaus','\tnop 5')
w('kende:','\tmvkl .S2 0x80008f20,b5','\tmvkh .S2 0x80008f20,b5','\tb .S2 b5','\tnop 5')
# ---- data
w('\t.section .kdaten,"a"','\t.align 2','\t.globl kaktiv','\t.globl kstand','kkonst:\t.word '+','.join(F(x) for x in KN),'kaktiv:\t.word 0,0,0,0   ; active, protection counter, protection has switched off','kstand:')
ms=lambda t:1-math.exp(-8/48000/(t/1000))
AT=[.5,1,1.5,2,3,4,5,7,10,15,20,30,40,60,80,100]; RL=[30,40,60,80,110,145,180,220,300,440,600,800,1000,1300,1600,2000]; LG=20*math.log10(2)
for c in range(8): w('\t.word 0,'+','.join(F(x) for x in (-20/LG,.75,0,0,0,1.0,ms(10),ms(180))))
w('\t.section .kwert,"a"','\t.align 2','kwerte:','\t.word 0,%s,0,%s,0,0'%(F(-1/LG),F(.5/LG)))
RATIO=[1.5,2,3,4,6,10,20,1000]
w('\t.word '+','.join(F(1-1/x) for x in RATIO),'kgrenz:\t.byte 2,51,8,25,16,16,0,0')
w('\t.section .kzeit,"a"','\t.align 2','kzeit0:','\t.word '+','.join(F(ms(x)) for x in AT),'\t.word '+','.join(F(ms(x)) for x in RL),'kzeit = kzeit0-256')
open('komp.s','w').write('\n'.join(o)+'\n')
