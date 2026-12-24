; ================= Version 1.47: own EQ frequencies, low cut, compressor and EQ in Zoom's scenes =================
; Layout of the extra values: see feld.s
	.section .neu,"ax"
	.globl eqhaken
	.globl laden7
; ---- Zoom's filter calculation (dispatcher c048d148, entry 1). b15+12 = return address of the setter, a0/a1/a2 = slot
eqhaken:
	mv .L2 b3,b30
	ldw .D2T2 *+b15(12),b16
	mvkl .S2 0xc048c7c4,b17
	mvkh .S2 0xc048c7c4,b17
	mvk .S2 0x3d0,b18
	nop 1
	sub .L2 b16,b17,b17
	mv .L1 a2,a18
	mv .L1 a1,a19
	mv .L1 a0,a26
	cmpltu .L2 b17,b18,b0
	[!b0] b .S1 eqraus
	mvk .S2 0x114,b18
	cmpeq .L2 b17,b18,b1
	mvk .S2 0x1ae,b18
	cmpeq .L2 b17,b18,b2
	nop 1
	mv .L1X b1,a1
	mv .L1X b2,a2
	[a1] mv .L1 a19,a18
	[a2] mv .L1 a26,a18
	callp .S2 basis,b3
	callp .S2 dbfein,b3
; type 8 high, 9 low, 10 mid
	mvk .S2 8,b18
	cmpeq .L2 b8,b18,b0
	mvk .S2 9,b18
	cmpeq .L2 b8,b18,b1
	mvk .S2 10,b18
	cmpeq .L2 b8,b18,b2
	mv .L1X b0,a0
	mv .L1X b1,a1
	mv .L1X b2,a2
	mvk .S1 12,a29
	[a1] mvk .S1 8,a29
	[a2] mvk .S1 10,a29
	mvkl .S1 0x3b03126f,a21
	mvkh .S1 0x3b03126f,a21
	[a1] mvkl .S1 0x3e4ccccd,a21
	[a1] mvkh .S1 0x3e4ccccd,a21
	[a2] mvkl .S1 0x41a00000,a21
	[a2] mvkh .S1 0x41a00000,a21
	callp .S2 hzhol,b3
	[!a0] b .S1 eqguete
	nop 5
	[a2] mv .L2X a22,b4
	[a2] b .S1 eqguete
	nop 5
; low and high: Zoom's corner frequency depends on the gain and is shifted in proportion to 100 Hz or 10 kHz
	mpysp .M2X b4,a22,b4
	nop 3
	b .S1 eqraus
	nop 5
eqguete:
	[!a2] b .S1 eqraus
	ldbu .D1T1 *+a17(17),a20
	nop 4
	sub .L1 a20,1,a16
	mvk .S1 80,a19
	cmpltu .L1 a16,a19,a0
	[!a0] b .S1 eqraus
	mvkl .S1 0x3e4ccccd,a21
	mvkh .S1 0x3e4ccccd,a21
	nop 3
	callp .S2 wandel,b3
	mv .L1 a22,a8
eqraus:
	mv .L2 b30,b3
	mvkl .S2 filter,b31
	mvkh .S2 filter,b31
	bnop .S2 b31,5
; a18 slot -> a17 address of the extra values of the channel (slot 6/7 = channel 7, 8/9 = channel 8)
basis:
	mvk .S1 6,a16
	cmpgtu .L1 a18,a16,a19
	mvk .S1 8,a16
	cmpgtu .L1 a18,a16,a20
	sub .L1 a18,a19,a16
	sub .L1 a16,a20,a16
	shl .S1 a16,4,a16
	mvkl .S1 worte,a17
	mvkh .S1 worte,a17
	b .S2 b3
	add .L1 a17,a16,a17
	add .L1 a16,a16,a16
	add .L1 a17,a16,a17
	nop 2
; a20 step from 1, a21 base value -> a22 = a21 * 2^((a20-1)/12)
wandel:
	sub .L1 a20,1,a20
	mvk .S1 43,a23
	mpy .M1 a20,a23,a23
	mvkl .S1 halbton,a25
	mvkh .S1 halbton,a25
	shru .S1 a23,9,a23
	mvk .S1 12,a24
	mpy .M1 a23,a24,a24
	nop 1
	sub .L1 a20,a24,a24
	ldw .D1T1 *+a25[a24],a24
	nop 4
	mpysp .M1 a24,a21,a22
	shl .S1 a23,23,a23
	b .S2 b3
	nop 1
	nop 1
	add .L1 a22,a23,a22
	nop 2
; ---- set the low cut of a slot (a4), sample rate in rate: 0 44.1 / 1 48 / 2 96
lcsetz:
	mv .L1 a4,a18
	mv .L2 b3,b30
	callp .S2 basis,b3
	mvk .S1 6,a29
	mvkl .S1 0x41a00000,a21
	mvkh .S1 0x41a00000,a21
	callp .S2 hzhol,b3
	mv .L2 b30,b3
	mvkl .S1 rate,a16
	mvkh .S1 rate,a16
	ldw .D1T2 *+a16(0),b4
	nop 4
	mv .L2X a0,b0
	mvkl .S2 lcfest,b31
	mvkh .S2 lcfest,b31
	[!b0] b .S2 b31
	nop 5
	stw .D2T2 b3,*b15--(8)
	stw .D2T1 a10,*b15--(8)
	addk .S2 -32,b15
	mv .L1 a4,a10
	mvkl .S1 0x3f34fdf4,a8
	mvkh .S1 0x3f34fdf4,a8
	mvk .S1 0,a6
	mvk .S2 0,b6
	mv .L2X a22,b4
	mvk .S2 3,b8
	add .L1X 8,b15,a4
	nop 1
	callp .S2 filter,b3
	mvkl .S1 0x11819cf8,a17
	mvkh .S1 0x11819cf8,a17
	shl .S1 a10,5,a16
	addad .D1 a16,a10,a16
	add .L1 a17,a16,a17
	ldw .D2T1 *+b15(8),a4
	ldw .D2T1 *+b15(12),a5
	ldw .D2T1 *+b15(16),a6
	ldw .D2T1 *+b15(20),a7
	ldw .D2T1 *+b15(24),a8
	addk .S2 32,b15
	stw .D1T1 a4,*+a17(0)
	stw .D1T1 a5,*+a17(4)
	stw .D1T1 a6,*+a17(8)
	stw .D1T1 a7,*+a17(12)
	stw .D1T1 a8,*+a17(16)
	ldw .D2T1 *++b15(8),a10
	ldw .D2T2 *++b15(8),b3
	nop 4
	bnop .S2 b3,5
; ---- after every complete setup (scene, project, power-on): Zoom's EQ and pan, then low cut and compressor
laden7:
	stw .D2T2 b3,*b15--(8)
	stw .D2T1 a10,*b15--(8)
	stw .D2T1 a11,*b15--(8)
	mvkl .S1 worte,a4
	mvkh .S1 worte,a4
	callp .S2 zpruef,b3
	callp .S2 eqalle,b3
	mvk .S1 0,a10
	mvkl .S1 kaktiv,a3
	mvkh .S1 kaktiv,a3
	stw .D1T1 a10,*+a3(8)
lplatz:
	mv .L1 a10,a4
	callp .S2 lcsetz,b3
	add .L1 1,a10,a10
	mvk .S1 10,a1
	cmpltu .L1 a10,a1,a1
	[a1] b .S1 lplatz
	nop 5
	mvk .S1 0,a11
lkanal:
	mv .L1 a11,a4
	mvk .S2 1,b4
	callp .S2 ksetz,b3
	mv .L1 a11,a4
	callp .S2 zusatz,b3
	add .L1 1,a11,a11
	cmpgtu .L1 8,a11,a1
	[a1] b .S1 lkanal
	nop 5
	ldw .D2T1 *++b15(8),a11
	ldw .D2T1 *++b15(8),a10
	ldw .D2T2 *++b15(8),b3
	nop 4
	bnop .S2 b3,5
