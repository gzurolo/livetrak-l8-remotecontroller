	.section .haken,"ax"
	nop 1
	nop 1
	nop 1
	nop 1
	nop 1
	nop 1
	b .S1 bruecke
	nop 5
	.section .bruecke,"ax"
	.globl bruecke
	nop 1
	nop 1
	nop 1
	nop 1
	nop 1
bruecke:
	mvkl .S2 komp,b31
	mvkh .S2 komp,b31
	bnop .S2 b31,5
	.section .kein,"ax"
	.globl komp
komp:
	mvkl .S2 kaktiv,b31
	mvkh .S2 kaktiv,b31
	ldw .D2T2 *+b31(0),b2
	nop 4
	[!b2] b .S2 kzurueck
	nop 5
	mvkl .S2 ksave,b31
	mvkh .S2 ksave,b31
	stdw .D2T1 a1:a0,*+b31(0)
	stdw .D2T1 a3:a2,*+b31(8)
	stdw .D2T1 a5:a4,*+b31(16)
	stdw .D2T1 a7:a6,*+b31(24)
	stdw .D2T1 a9:a8,*+b31(32)
	stdw .D2T1 a11:a10,*+b31(40)
	stdw .D2T1 a13:a12,*+b31(48)
	stdw .D2T1 a15:a14,*+b31(56)
	stdw .D2T1 a17:a16,*+b31(64)
	stdw .D2T1 a19:a18,*+b31(72)
	stdw .D2T1 a21:a20,*+b31(80)
	stdw .D2T1 a23:a22,*+b31(88)
	stdw .D2T1 a25:a24,*+b31(96)
	stdw .D2T2 b1:b0,*+b31(128)
	stdw .D2T2 b5:b4,*+b31(144)
	stdw .D2T2 b7:b6,*+b31(152)
	stdw .D2T2 b9:b8,*+b31(160)
	stdw .D2T2 b11:b10,*+b31(168)
	stdw .D2T2 b13:b12,*+b31(176)
	stdw .D2T2 b15:b14,*+b31(184)
	stdw .D2T2 b17:b16,*+b31(192)
	stdw .D2T2 b19:b18,*+b31(200)
	stdw .D2T2 b21:b20,*+b31(208)
	stdw .D2T2 b23:b22,*+b31(216)
	stdw .D2T2 b25:b24,*+b31(224)
	stdw .D2T2 b27:b26,*+b31(232)
	stdw .D2T2 b29:b28,*+b31(240)
	stdw .D2T2 b31:b30,*+b31(248)
	b .S1 prechnen
	nop 5
	.section .komp,"ax"
krechnen:
	mvkl .S2 kkonst,b4
	mvkh .S2 kkonst,b4
	lddw .D2T2 *+b4(0),b7:b6
	lddw .D2T2 *+b4(8),b9:b8
	lddw .D2T2 *+b4(16),b11:b10
	lddw .D2T2 *+b4(24),b13:b12
	ldw .D2T2 *+b4(32),b14
	mvkl .S1 kstand,a12
	mvkh .S1 kstand,a12
	addk .S1 32,a10
	mv .L1 a10,a13
	mvk .S1 0,a11
	mvkl .S2 knie,b28
	mvkh .S2 knie,b28
	ldw .D2T2 *+b4(36),b5
kkanal:
	ldw .D2T2 *b28++(4),b9
	ldw .D2T2 *b28++(4),b21
	ldw .D1T1 *+a12(0),a1
	ldw .D1T1 *+a12(4),a16
	ldw .D1T1 *+a12(8),a17
	ldw .D1T1 *+a12(12),a18
	ldw .D1T1 *+a12(16),a19
	ldw .D1T1 *+a12(20),a20
	ldw .D1T2 *+a12(24),b20
	ldw .D1T2 *+a12(28),b24
	ldw .D1T2 *+a12(32),b25
	nop 4
	[!a1] mvk .S1 0,a17
	[!a1] mvk .S1 0,a18
	[!a1] mvkl .S2 0x3ab5eb08,b25
	[!a1] mvkh .S2 0x3ab5eb08,b25
	cmpgtsp .S1X a19,b5,a2
	cmpgtsp .S1X a20,b5,a0
	or .L1 a2,a0,a2
	or .L1 a2,a1,a1
	[!a1] b .S1 kruhe
	[a1] mvk .S1 1,a15
	cmpgtu .L1 6,a11,a1
	xor .L1 1,a1,a14
	mv .L1 a13,a3
	mvk .S2 8,b2
kteil:
	mv .L1 a3,a4
	mvk .S1 0,a5
	mv .L1 a14,a2
kspitze:
	lddw .D1T1 *+a4(0),a7:a6
	lddw .D1T1 *+a4(8),a9:a8
	lddw .D1T1 *+a4(16),a23:a22
	lddw .D1T1 *+a4(24),a25:a24
	nop 1
	abssp .S1 a6,a6
	cmpgt .L1 a6,a5,a0
	[a0] mv .L1 a6,a5
	abssp .S1 a7,a7
	cmpgt .L1 a7,a5,a0
	[a0] mv .L1 a7,a5
	abssp .S1 a8,a8
	cmpgt .L1 a8,a5,a0
	[a0] mv .L1 a8,a5
	abssp .S1 a9,a9
	cmpgt .L1 a9,a5,a0
	[a0] mv .L1 a9,a5
	abssp .S1 a22,a22
	cmpgt .L1 a22,a5,a0
	[a0] mv .L1 a22,a5
	abssp .S1 a23,a23
	cmpgt .L1 a23,a5,a0
	[a0] mv .L1 a23,a5
	abssp .S1 a24,a24
	cmpgt .L1 a24,a5,a0
	[a0] mv .L1 a24,a5
	abssp .S1 a25,a25
	cmpgt .L1 a25,a5,a0
	[a0] mv .L1 a25,a5
	[a2] b .S1 kspitze
	mvk .S1 0,a2
	addk .S1 256,a4
	nop 3
	extu .S1 a5,9,9,a6
	shru .S1 a5,23,a7
	addk .S1 -127,a7
	intsp .L1 a6,a6
	intsp .L1 a7,a7
	nop 2
	mpysp .M1X a6,b6,a6
	nop 3
	subsp .L1X b8,a6,a8
	mpysp .M1X a6,b7,a9
	addsp .L1 a7,a6,a7
	nop 2
	mpysp .M1 a8,a9,a8
	nop 3
	addsp .L1 a7,a8,a7
	nop 3
	subsp .L1 a7,a16,a7
	nop 3
	addsp .L1X a7,b9,a8
	mpysp .M1 a7,a17,a9
	cmpltsp .S1X a7,b9,a1
	nop 1
	mpysp .M1 a8,a8,a6
	mvk .S1 0,a22
	cmpltsp .S1 a8,a22,a2
	nop 1
	mpysp .M1 a6,a17,a6
	nop 3
	mpysp .M1X a6,b21,a6
	nop 3
	[a1] mv .L1 a6,a9
	[a2] mvk .S1 0,a9
	cmpgtsp .S1X a9,b14,a1
	[a1] mv .L1X b14,a9
	cmpgtsp .S1 a9,a19,a1
	subsp .L1 a9,a19,a9
	mv .L1X b25,a23
	[a1] mv .L1X b24,a23
	nop 1
	mpysp .M1 a9,a23,a9
	subsp .L1 a18,a20,a6
	nop 2
	addsp .L1 a19,a9,a19
	mpysp .M1X a6,b25,a6
	nop 3
	addsp .L1 a20,a6,a20
	nop 3
	subsp .L1 a20,a19,a6
	nop 3
	addsp .L1X a6,b12,a6
	nop 3
	sptrunc .L1 a6,a7
	nop 3
	intsp .L1 a7,a8
	addk .S1 -16,a7
	shl .S1 a7,23,a7
	nop 1
	subsp .L1 a6,a8,a6
	nop 3
	mpysp .M1X a6,b11,a8
	nop 3
	addsp .L1X a8,b10,a8
	nop 3
	mpysp .M1 a8,a6,a8
	nop 3
	addsp .L1X a8,b8,a8
	nop 3
	add .L1 a8,a7,a8
	mv .L2 b20,b29
	subsp .L2X a8,b29,b30
	mv .L2X a8,b20
	nop 2
	mpysp .M2 b30,b13,b30
	nop 3
	addsp .L2 b30,b30,b26
	addsp .L2 b29,b30,b16
	nop 2
	addsp .L2 b29,b26,b17
	addsp .L2 b16,b26,b18
	addsp .L2 b26,b26,b27
	nop 1
	addsp .L2 b17,b26,b19
	nop 1
	addsp .L2 b16,b27,b0
	addsp .L2 b17,b27,b1
	addsp .L2 b18,b27,b22
	addsp .L2 b19,b27,b23
	nop 3
	mv .L1 a3,a4
	mv .L1 a14,a2
kstell:
	lddw .D1T1 *+a4(0),a7:a6
	lddw .D1T1 *+a4(8),a9:a8
	lddw .D1T1 *+a4(16),a23:a22
	lddw .D1T1 *+a4(24),a25:a24
	nop 1
	mpysp .M1X a6,b16,a6
	mpysp .M1X a7,b17,a7
	mpysp .M1X a8,b18,a8
	mpysp .M1X a9,b19,a9
	mpysp .M1X a22,b0,a22
	mpysp .M1X a23,b1,a23
	mpysp .M1X a24,b22,a24
	mpysp .M1X a25,b23,a25
	nop 1
	stdw .D1T1 a7:a6,*+a4(0)
	stdw .D1T1 a9:a8,*+a4(8)
	stdw .D1T1 a23:a22,*+a4(16)
	stdw .D1T1 a25:a24,*+a4(24)
	[a2] b .S1 kstell
	mvk .S1 0,a2
	addk .S1 256,a4
	nop 3
	addk .S1 32,a3
	sub .L2 b2,1,b2
	[b2] b .S1 kteil
	nop 5
kfertig:
	stw .D1T1 a19,*+a12(16)
	stw .D1T1 a20,*+a12(20)
	stw .D1T2 b20,*+a12(24)
kweiter:
	cmpgtu .L1 6,a11,a1
	addk .S1 256,a13
	[!a1] addk .S1 256,a13
	add .L1 1,a11,a11
	cmpgtu .L1 8,a11,a1
	addk .S1 36,a12
	[a1] b .S1 kkanal
	nop 5
	b .S1 kende2
	nop 5
kruhe:
	mvk .S1 0,a19
	mvk .S1 0,a20
	mv .L2 b8,b20
	b .S1 kfertig
	nop 5
	.section .kein,"ax"
kende2:
	mvkl .S2 kaktiv,b31
	mvkh .S2 kaktiv,b31
	stw .D2T1 a15,*+b31(0)
	mvkl .S2 ksave,b31
	mvkh .S2 ksave,b31
	lddw .D2T1 *+b31(0),a1:a0
	lddw .D2T1 *+b31(8),a3:a2
	lddw .D2T1 *+b31(16),a5:a4
	lddw .D2T1 *+b31(24),a7:a6
	lddw .D2T1 *+b31(32),a9:a8
	lddw .D2T1 *+b31(40),a11:a10
	lddw .D2T1 *+b31(48),a13:a12
	lddw .D2T1 *+b31(56),a15:a14
	lddw .D2T1 *+b31(64),a17:a16
	lddw .D2T1 *+b31(72),a19:a18
	lddw .D2T1 *+b31(80),a21:a20
	lddw .D2T1 *+b31(88),a23:a22
	lddw .D2T1 *+b31(96),a25:a24
	lddw .D2T2 *+b31(128),b1:b0
	lddw .D2T2 *+b31(144),b5:b4
	lddw .D2T2 *+b31(152),b7:b6
	lddw .D2T2 *+b31(160),b9:b8
	lddw .D2T2 *+b31(168),b11:b10
	lddw .D2T2 *+b31(176),b13:b12
	lddw .D2T2 *+b31(184),b15:b14
	lddw .D2T2 *+b31(192),b17:b16
	lddw .D2T2 *+b31(200),b19:b18
	lddw .D2T2 *+b31(208),b21:b20
	lddw .D2T2 *+b31(216),b23:b22
	lddw .D2T2 *+b31(224),b25:b24
	lddw .D2T2 *+b31(232),b27:b26
	lddw .D2T2 *+b31(240),b29:b28
	lddw .D2T2 *+b31(248),b31:b30
	nop 4
kzurueck:
	mvkl .S2 0x80005480,b4
	mvkh .S2 0x80005480,b4
	b .S2 b4
	or .L2X 0,a9,b4
	add .L2X b9,a10,b31
	nop 3
	.section .kstell,"ax"
	.globl kstelle
kstelle:
	mvkl .S1 kgrenz,a3
	mvkh .S1 kgrenz,a3
	ldbu .D1T1 *+a3[a12],a5
	mvkl .S1 kstand,a7
	mvkh .S1 kstand,a7
	mvk .S1 36,a6
	mpy .M1 a11,a6,a6
	cmpltu .L1 a13,a5,a1
	[!a1] b .S2 b3
	add .L1 a7,a6,a7
	mvkl .S1 kwerte,a8
	mvkh .S1 kwerte,a8
	cmpltu .L1 3,a12,a2
	cmpeq .L1 0,a12,a1
	[a2] mvk .S1 7,a6
	[a2] b .S1 ktempo
	intsp .L1 a13,a9
	ldw .D1T1 *+a8[a12],a5
	cmpeq .L1 2,a12,a2
	nop 3
	mpysp .M1 a9,a5,a5
	addaw .D1 a8,a13,a4
	ldw .D1T1 *+a4(24),a4
	nop 4
	[a2] mv .L1 a4,a5
	[a1] mv .L1 a13,a5
	b .S1 kmelde
	stw .D1T1 a5,*+a7[a12]
	nop 4
	.section .kstell2,"ax"
ktempo:
	mvkl .S1 kzeit,a4
	mvkh .S1 kzeit,a4
	shl .S1 a12,4,a5
	add .L1 a5,a13,a5
	ldw .D1T1 *+a4[a5],a5
	add .L1 3,a12,a6
	nop 3
	stw .D1T1 a5,*+a7[a6]
kmelde:
	mvkl .S1 kaktiv,a3
	mvkh .S1 kaktiv,a3
	mvk .S1 1,a5
	mv .L1 a12,a1
	[!a1] stw .D1T1 a5,*+a3(0)
	mvk .S1 0,a5
	[a1] b .S2 b3
	nop 5
	mv .L1 a13,a1
	[a1] stw .D1T1 a5,*+a3(8)
	b .S2 b3
	nop 5
	.section .schutz,"ax"
	.globl schutz
schutz:
	mvkl .S1 kaktiv,a5
	mvkh .S1 kaktiv,a5
	ldw .D1T1 *+a5(0),a1
	ldw .D1T1 *+a5(4),a6
	ldw .D1T1 *+a3(4),a7
	shl .S1 a4,3,a8
	nop 3
	shl .S1 a7,3,a9
	sub .L1 a9,a7,a9
	cmpgtu .L1 a8,a9,a2
	and .L1 a1,a2,a2
	mv .L1 a6,a1
	[a1] add .L1 -1,a6,a6
	[a2] addk .S1 256,a6
	mvk .S1 768,a0
	cmpgtu .L1 a6,a0,a1
	[a1] mvk .S1 0,a6
	stw .D1T1 a6,*+a5(4)
	[!a1] b .S1 kende
	[a1] mvk .S1 1,a0
	[a1] stw .D1T1 a0,*+a5(8)
	mvkl .S1 kstand,a6
	mvkh .S1 kstand,a6
	mvk .S1 0,a7
	mvk .S1 8,a1
	mvkl .S1 prec,a8
	mvkh .S1 prec,a8
kaus:
	stw .D1T1 a7,*+a6(0)
	stw .D1T1 a7,*+a8(0)
	sub .L1 a1,1,a1
	addk .S1 36,a6
	addk .S1 104,a8
	[a1] b .S1 kaus
	nop 5
kende:
	mvkl .S2 0x80008f20,b5
	mvkh .S2 0x80008f20,b5
	b .S2 b5
	nop 5
	.section .kdaten,"a"
	.align 2
	.globl kaktiv
	.globl kstand
kkonst:	.word 0x34000000,0x3eafaace,0x3f800000,0x3f000000,0x3f280e6b,0x3eafe32a,0x41800000,0x3e000000,0x41400000,0x3b03126f
kaktiv:	.word 0,0,0,0   ; active, protection counter, protection has switched off
kstand:
	.word 0,0xc0549a78,0x3f400000,0x00000000,0x00000000,0x00000000,0x3f800000,0x3c8766e0,0x3a729d14
	.word 0,0xc0549a78,0x3f400000,0x00000000,0x00000000,0x00000000,0x3f800000,0x3c8766e0,0x3a729d14
	.word 0,0xc0549a78,0x3f400000,0x00000000,0x00000000,0x00000000,0x3f800000,0x3c8766e0,0x3a729d14
	.word 0,0xc0549a78,0x3f400000,0x00000000,0x00000000,0x00000000,0x3f800000,0x3c8766e0,0x3a729d14
	.word 0,0xc0549a78,0x3f400000,0x00000000,0x00000000,0x00000000,0x3f800000,0x3c8766e0,0x3a729d14
	.word 0,0xc0549a78,0x3f400000,0x00000000,0x00000000,0x00000000,0x3f800000,0x3c8766e0,0x3a729d14
	.word 0,0xc0549a78,0x3f400000,0x00000000,0x00000000,0x00000000,0x3f800000,0x3c8766e0,0x3a729d14
	.word 0,0xc0549a78,0x3f400000,0x00000000,0x00000000,0x00000000,0x3f800000,0x3c8766e0,0x3a729d14
	.section .kwert,"a"
	.align 2
kwerte:
	.word 0,0xbe2a152d,0,0x3daa152d,0,0
	.word 0x3eaaaaab,0x3f000000,0x3f2aaaab,0x3f400000,0x3f555555,0x3f666666,0x3f733333,0x3f7fbe77
kgrenz:	.byte 2,51,8,25,16,16,0,0
	.section .kzeit,"a"
	.align 2
kzeit0:
	.word 0x3e9122cf,0x3e1d33e5,0x3dd75e7c,0x3da3bfc1,0x3d5d599b,0x3d2728f5,0x3d064869,0x3cc0be73,0x3c8766e0,0x3c35096d,0x3c07f74d,0x3bb58a2a,0x3b883fd1,0x3b35cab6,0x3b086426,0x3ada457a
	.word 0x3bb58a2a,0x3b883fd1,0x3b35cab6,0x3b086426,0x3ac6718e,0x3a969228,0x3a729d14,0x3a4684cc,0x3a119859,0x39c68e6c,0x39919d86,0x395a6e3a,0x392ebf84,0x39066c99,0x38da7124,0x38aec161
kzeit = kzeit0-256
