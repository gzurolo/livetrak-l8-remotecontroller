; ================= Version 1.48: main task - free EQ points, knee, names =================
; Layout of the extra values: see feld.s
	.section .psetz,"ax"
	.globl psetz
; ---- a4 = channel 0-7: calculate the target values of the three points from the scene block
psetz:
	stw .D2T2 b3,*b15--(8)
	stw .D2T1 a10,*b15--(8)
	stw .D2T1 a11,*b15--(8)
	stw .D2T1 a12,*b15--(8)
	stw .D2T1 a13,*b15--(8)
	stw .D2T1 a14,*b15--(8)
	stw .D2T2 b11,*b15--(8)
	stw .D2T2 b12,*b15--(8)
	stw .D2T2 b13,*b15--(8)
	addk .S2 -48,b15
	mv .L1 a4,a14
	mvk .S1 104,a5
	mpy .M1 a4,a5,a5
	mvkl .S1 prec,a10
	mvkh .S1 prec,a10
	add .L1 a10,a5,a10
	BASIS a4
	mv .L1 a17,a11
	addk .S1 18,a11
	mvkl .S1 kaktiv,a3
	mvkh .S1 kaktiv,a3
	ldw .D1T1 *+a3(8),a1
	ldhu .D1T1 *+a11(0),a5
	ldhu .D1T1 *+a11(4),a6
	ldhu .D1T1 *+a11(8),a7
	ldw .D1T1 *+a10(0),a12
	nop 4
	or .L1 a5,a6,a5
	or .L1 a5,a7,a5
	extu .S1 a5,16,31,a13
	[a1] mvk .S1 0,a13
	or .L1 a12,a13,a1
	[!a1] b .S1 pende
	mvk .S2 0,b11
	mv .L1 a12,a1
	mvk .S1 1,a5
	mvk .S1 0,a6
	nop 1
; already running: stop first, then swap the target values
	[a1] stw .D1T1 a5,*+a10(0)
	[a1] stw .D1T1 a6,*+a10(4)
ppunkt:
	mv .L1X b11,a5
	shl .S1 a5,2,a5
	add .L1 a11,a5,a17
	mv .L1 a17,a16
	mvk .S1 0,a29
	mvkl .S1 0x41a00000,a21
	mvkh .S1 0x41a00000,a21
	callp .S2 hzhol,b3
	[!a0] mvkl .S1 0x447e0000,a22
	[!a0] mvkh .S1 0x447e0000,a22
	mv .L2X a22,b12
	ldhu .D1T1 *+a16(2),a20
	mvkl .S1 0x3e4ccccd,a21
	mvkh .S1 0x3e4ccccd,a21
	nop 2
	shru .S1 a20,9,a20
	sub .L1 a20,1,a5
	mvk .S1 80,a6
	cmpltu .L1 a5,a6,a1
	[!a1] mvk .S1 29,a20
	callp .S2 wandel,b3
	mv .L2X a22,b13
	b .S1 pweit
	nop 5
	.section .pzwei,"ax"
pweit:
	ldhu .D1T1 *+a16(2),a5
	ldhu .D1T1 *+a16(0),a1
	mvkl .S1 0x3dcccccd,a7
	mvkh .S1 0x3dcccccd,a7
	mv .L1 a13,a2
	extu .S1 a5,23,23,a5
	mvk .S1 301,a6
	cmpltu .L1 a5,a6,a0
	[!a0] mvk .S1 150,a5
	addk .S1 -150,a5
	intsp .L1 a5,a5
	shru .S1 a1,15,a1
	and .L1 a1,a2,a1
	nop 1
	mpysp .M1 a5,a7,a5
	nop 3
	[!a1] mvk .S1 0,a5
	stw .D2T1 a5,*+b15(32)
	mv .L1 a12,a1
	[a1] b .S1 pziel
	mv .L1X b11,a5
	shl .S1 a5,4,a5
	add .L1 a10,a5,a17
	addk .S1 8,a17
	mvk .S1 0,a6
; channel was off: start values = the same filter at 0 dB, which is exactly "unchanged"
	callp .S2 pfil,b3
pziel:
	mv .L1X b11,a5
	shl .S1 a5,4,a5
	add .L1 a10,a5,a17
	ldw .D2T1 *+b15(32),a6
	addk .S1 56,a17
	nop 3
	callp .S2 pfil,b3
	add .L2 1,b11,b11
	cmpgtu .L2 3,b11,b0
	[b0] b .S1 ppunkt
	nop 5
pfertig:
	mv .L1 a12,a1
	[a1] b .S1 plauf
	mvk .S1 6,a5
	cmpgtu .L1 a14,a5,a6
	add .L1 a14,a6,a6
	shl .S1 a6,5,a6
	mvkl .S1 pstate,a7
	mvkh .S1 pstate,a7
	add .L1 a7,a6,a7
	mvk .S1 5,a5
	cmpgtu .L1 a14,a5,a1
	mvk .S1 8,a2
	[a1] mvk .S1 16,a2
	mvk .S1 0,a5
pnull:
	stw .D1T1 a5,*a7++(4)
	sub .L1 a2,1,a2
	[a2] b .S1 pnull
	nop 5
plauf:
	mvk .S1 1000,a5
	stw .D1T1 a5,*+a10(4)
	mv .L1 a13,a1
	mvk .S1 3,a5
	[a1] mvk .S1 1,a5
	stw .D1T1 a5,*+a10(0)
	mvkl .S1 kaktiv,a3
	mvkh .S1 kaktiv,a3
	mvk .S1 1,a5
	stw .D1T1 a5,*+a3(0)
pende:
	addk .S2 48,b15
	ldw .D2T2 *++b15(8),b13
	ldw .D2T2 *++b15(8),b12
	ldw .D2T2 *++b15(8),b11
	ldw .D2T1 *++b15(8),a14
	ldw .D2T1 *++b15(8),a13
	ldw .D2T1 *++b15(8),a12
	ldw .D2T1 *++b15(8),a11
	ldw .D2T1 *++b15(8),a10
	ldw .D2T2 *++b15(8),b3
	nop 4
	bnop .S2 b3,5
	.section .pdrei,"ax"
; ---- a6 gain in dB, a17 destination, b12 frequency, b13 Q; temporary storage in the frame of psetz
pfil:
	stw .D2T2 b3,*+b15(36)
	stw .D2T1 a17,*+b15(40)
	stw .D2T1 a6,*+b15(44)
	add .L1X 8,b15,a4
	mv .L2 b12,b4
	mvk .S2 0,b6
	mvk .S2 10,b8
	mv .L1X b13,a8
	callp .S2 filter,b3
	ldw .D2T1 *+b15(8),a4
	ldw .D2T1 *+b15(12),a5
	ldw .D2T1 *+b15(16),a6
	ldw .D2T1 *+b15(24),a7
	ldw .D2T1 *+b15(40),a17
	ldw .D2T1 *+b15(44),a1
	ldw .D2T2 *+b15(36),b3
	nop 4
	[!a1] mvkl .S1 0x3f800000,a4
	[!a1] mvkh .S1 0x3f800000,a4
	stw .D1T1 a4,*+a17(0)
	stw .D1T1 a5,*+a17(4)
	b .S2 b3
	stw .D1T1 a6,*+a17(8)
	stw .D1T1 a7,*+a17(12)
	nop 3
; ---- end of the complete setup: a4 = channel, knee and EQ points
	.globl zusatz
zusatz:
	stw .D2T2 b3,*b15--(8)
	stw .D2T1 a10,*b15--(8)
	mv .L1 a4,a10
	callp .S2 knsetz,b3
	mv .L1 a10,a4
	callp .S2 psetz,b3
	ldw .D2T1 *++b15(8),a10
	ldw .D2T2 *++b15(8),b3
	nop 4
	bnop .S2 b3,5
; ---- a4 = channel: knee from the scene block
knsetz:
	BASIS a4
	ldhu .D1T1 *+a17(4),a5
	nop 4
	extu .S1 a5,17,28,a5
	mvk .S1 13,a6
	mvkl .S1 ktab,a7
	mvkh .S1 ktab,a7
	nop 1
	sub .L1 a5,1,a5
	cmpltu .L1 a5,a6,a1
	[!a1] mvk .S1 6,a5
	addad .D1 a7,a5,a7
	lddw .D1T1 *+a7(0),a7:a6
	mvkl .S1 knie,a3
	mvkh .S1 knie,a3
	addad .D1 a3,a4,a3
	b .S2 b3
	stdw .D1T1 a7:a6,*+a3(0)
	nop 4
	.section .pvier,"ax"
; ---- op 20: one byte of the names, slot = number 0-127, extra*16 + value; also into Zoom's comparison copy, so names do not count as "changed"
	.globl o_byte
o_byte:
	shl .S1 a12,4,a5
	or .L1 a5,a13,a5
	shru .S1 a11,4,a4
	extu .S1 a11,28,28,a6
	BASIS a4
	add .L1 a17,a6,a17
	addk .S1 32,a17
	stb .D1T1 a5,*+a17(0)
	addk .S1 KOPIE,a17
	b .S1 naechster
	stb .D1T1 a5,*+a17(0)
	nop 4
; ---- Zoom's low cut setup (a4 slot, b4 sample rate): recalculate the EQ points of the channel afterwards
	.globl lcinit
lcinit:
	stw .D2T2 b3,*b15--(8)
	stw .D2T1 a10,*b15--(8)
	mv .L1 a4,a10
	mvkl .S1 rate,a16
	mvkh .S1 rate,a16
	stw .D1T2 b4,*+a16(0)
	callp .S2 lcsetz,b3
	mvk .S1 6,a5
	cmpgtu .L1 a10,a5,a5
	mvk .S1 8,a6
	cmpgtu .L1 a10,a6,a6
	sub .L1 a10,a5,a4
	sub .L1 a4,a6,a4
	callp .S2 psetz,b3
	ldw .D2T1 *++b15(8),a10
	ldw .D2T2 *++b15(8),b3
	nop 4
	bnop .S2 b3,5
	.section .pdaten,"a"
	.align 3
	.globl pstate
	.globl knie
	.globl slotgr
pstate:	.space 320
; knee per channel: half the width in octaves, 1/(4*half width)
knie:	.word 0x3f000000,0x3f000000
	.word 0x3f000000,0x3f000000
	.word 0x3f000000,0x3f000000
	.word 0x3f000000,0x3f000000
	.word 0x3f000000,0x3f000000
	.word 0x3f000000,0x3f000000
	.word 0x3f000000,0x3f000000
	.word 0x3f000000,0x3f000000
ktab:	.word 0x00000000,0x00000000
	.word 0x3daaaaab,0x40400000
	.word 0x3e2aaaab,0x3fc00000
	.word 0x3e800000,0x3f800000
	.word 0x3eaaaaab,0x3f400000
	.word 0x3ed55555,0x3f19999a
	.word 0x3f000000,0x3f000000
	.word 0x3f155555,0x3edb6db7
	.word 0x3f2aaaab,0x3ec00000
	.word 0x3f400000,0x3eaaaaab
	.word 0x3f555555,0x3e99999a
	.word 0x3f6aaaab,0x3e8ba2e9
	.word 0x3f800000,0x3e800000
slotgr:	.byte 2,2,61,61,61,61,61,61,97,61,2,1,128,128,2,8,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2
	.section .prec,"a"
	.align 3
	.globl prec
prec:	.space 832
