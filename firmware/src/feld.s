; ================= Version 1.50: packed extra values in the scene block =================
; from "worte" on 48 bytes per channel, channels 1-8 (half words):
;  +0  bits 0-7 ratio in tenths 10-200 (201 = limit), bits 8-14 makeup in 0.1 dB (0-120)
;  +2  bits 0-9 attack in 0.1 ms (5-1000; 0 = compressor never set), bits 10-15 threshold (0 to -50 dB)
;  +4  bits 0-10 release in ms (30-2000), bits 11-14 knee (0 = default 6 dB, else dB+1), bit 15 compressor on
;  +6 Low Cut, +8 Low, +10 Mid, +12 High: Hz (20-20479), 0 = Zoom's default
;  +14 high, +15 mid, +16 low: 4*Zoom step + tenths (1-4), only valid while the step matches; +17 Q of mid (0 = default, 1-80)
;  +18, +22, +26 point 1-3: bits 0-14 Hz, bit 15 on; +2: bits 0-8 gain in 0.1 dB (150 = 0 dB), bits 9-15 Q (1-80)
;  +30 GAIN target (channels 1-6 only, only for the website): bits 0-11 tenths of a degree, bit 12 Hi-Z or -26 dB, bit 13 present
;  +32 name: flags and 15 bytes
; +508 mark. If it is missing, the whole area counts as empty (scenes from 1.30 to 1.49).
KENN = 0x3546384c              ; "L8F5"
KOPIE = 0x3524                 ; distance to Zoom's copy for comparison (EDITED)
	.macro BASIS k        ; channel \k -> a17
	shl .S1 \k,4,a29
	mvkl .S1 worte,a17
	mvkh .S1 worte,a17
	add .L1 a17,a29,a17
	add .L1 a29,a29,a29
	add .L1 a17,a29,a17
	.endm
	.section .fein,"ax"
; ---- a17 channel, a29 offset, a21 base value for 20 Hz -> a0 = valid, a22 = a21*Hz/20
hzhol:
	add .L1 a17,a29,a27
	ldhu .D1T1 *+a27(0),a28
	mvk .S1 20460,a30
	nop 3
	extu .S1 a28,17,17,a28
	addk .S1 -20,a28
	cmpltu .L1 a28,a30,a0
	addk .S1 20,a28
	intsp .L1 a28,a28
	mvkl .S1 0x3d4ccccd,a30
	mvkh .S1 0x3d4ccccd,a30
	mpysp .M1 a21,a30,a30
	nop 3
	mpysp .M1 a28,a30,a22
	b .S2 b3
	nop 5
; ---- Zoom's EQ: tenths added to the gain (a6), corner frequency (b4) or Q (a8) interpolated
dbfein:
	mvk .S2 8,b18
	cmpeq .L2 b8,b18,b0
	mvk .S2 9,b18
	cmpeq .L2 b8,b18,b1
	mvk .S1 15,a29
	mvkl .S1 0xc054ebe8,a31
	mvkh .S1 0xc054ebe8,a31
	[b0] mvk .S1 14,a29
	[b0] addk .S1 -496,a31
	[b1] mvk .S1 16,a29
	[b1] addk .S1 -248,a31
	add .L1 a17,a29,a27
	ldbu .D1T1 *+a27(0),a28
	mvkl .S1 0x41700000,a19
	mvkh .S1 0x41700000,a19
	addsp .L1 a6,a19,a19
	nop 3
	addsp .L1 a19,a19,a19
	nop 3
	sptrunc .L1 a19,a19
	nop 3
	shl .S1 a19,2,a20
	sub .L1 a28,a20,a28
	sub .L1 a28,1,a20
	mvk .S1 4,a22
	cmpltu .L1 a20,a22,a1
	[!a1] b .S2 b3
	nop 5
	intsp .L1 a28,a28
	mvkl .S1 0x3dcccccd,a22
	mvkh .S1 0x3dcccccd,a22
	add .L1 1,a19,a19
	mpysp .M1 a28,a22,a28
	ldw .D1T1 *+a31[a19],a21
	or .L2 b0,b1,b0
	mv .L1 a8,a22
	nop 1
	addsp .L1 a6,a28,a6
	[b0] mv .L1X b4,a22
	subsp .L1 a21,a22,a21
	addsp .L1 a28,a28,a28
	nop 3
	mpysp .M1 a21,a28,a21
	nop 3
	addsp .L1 a22,a21,a22
	nop 3
	[!b0] mv .L1 a22,a8
	[b0] mv .L2X a22,b4
	b .S2 b3
	nop 5
; ---- clear the tenths of a Zoom band: a11 slot, a12 band
feinweg:
	mv .L2 b3,b29
	mv .L1 a11,a18
	callp .S2 basis,b3
	add .L1 a17,a12,a17
	mvk .S1 0,a28
	b .S2 b29
	stb .D1T1 a28,*+a17(14)
	nop 4
; ---- recalculate low cut (a12 = 3) or a Zoom band (4 high, 5 mid, 6 low) of channel a11
feq:
	mvk .S1 7,a1
	cmpeq .L1 a11,a1,a1
	add .L1 a11,a1,a11
	mvk .S1 5,a1
	cmpgtu .L1 a11,a1,a14
	mvk .S1 4,a5
	sub .L1 a12,a5,a12
	mvk .S1 0,a5
	cmplt .L1 a12,a5,a1
	[a1] b .S1 eqlc
	mvk .S1 48,a5
	mpy .M1 a11,a5,a5
	mvkl .S1 0xc0416338,a3
	mvkh .S1 0xc0416338,a3
	add .L1 a3,a5,a3
	shl .S1 a12,3,a5
	add .L1 a3,a5,a3
	ldw .D1T1 *+a3(0),a13
	mv .L1 a11,a4
	mv .L2X a12,b4
	nop 2
	callp .S2 geteq2,b3
	mv .L2X a4,b12
	b .S1 eqeng
	nop 5
eqlc:
	mv .L1 a11,a4
	callp .S2 lcsetz,b3
	mv .L1 a14,a1
	[!a1] b .S1 naechster
	mvk .S1 0,a14
	add .L1 1,a11,a11
	nop 3
	b .S1 eqlc
	nop 5
	.section .fein2,"ax"
; ---- a4 channel, b4 1 = also on/off: calculate the compressor from the scene block
ksetz:
	stw .D2T2 b3,*b15--(8)
	stw .D2T1 a10,*b15--(8)
	stw .D2T1 a11,*b15--(8)
	stw .D2T1 a12,*b15--(8)
	stw .D2T1 a13,*b15--(8)
	stw .D2T1 a14,*b15--(8)
	BASIS a4
	mvk .S1 36,a5
	mpy .M1 a4,a5,a5
	mvkl .S1 kstand,a10
	mvkh .S1 kstand,a10
	add .L1 a10,a5,a10
	mv .L1X b4,a11
	ldhu .D1T1 *+a17(0),a12
	ldhu .D1T1 *+a17(2),a13
	ldhu .D1T1 *+a17(4),a14
	nop 4
	extu .S1 a13,22,22,a1
	[!a1] mvk .S1 40,a12
	[!a1] mvk .S1 20580,a13
	[!a1] mvk .S1 180,a14
; threshold
	shru .S1 a13,10,a5
	mvk .S1 50,a6
	cmpgtu .L1 a5,a6,a1
	[a1] mv .L1 a6,a5
	intsp .L1 a5,a5
	mvkl .S1 0xbe2a152d,a6
	mvkh .S1 0xbe2a152d,a6
	nop 1
	mpysp .M1 a5,a6,a5
; makeup
	extu .S1 a12,17,25,a7
	mvk .S1 120,a6
	cmpgtu .L1 a7,a6,a1
	[a1] mv .L1 a6,a7
	intsp .L1 a7,a7
	mvkl .S1 0x3c8810f1,a6
	mvkh .S1 0x3c8810f1,a6
	stw .D1T1 a5,*+a10(4)
	mpysp .M1 a7,a6,a7
	nop 3
	stw .D1T1 a7,*+a10(12)
; ratio: 1 - 10/tenths
	extu .S1 a12,24,24,a5
	mvk .S1 10,a6
	sub .L1 a5,a6,a6
	mvk .S1 191,a7
	cmpltu .L1 a6,a7,a1
	[!a1] mvk .S1 40,a5
	intsp .L1 a5,a5
	mvkl .S1 0x41200000,a4
	mvkh .S1 0x41200000,a4
	nop 1
	mv .L2X a5,b4
	callp .S2 teile,b3
	mvkl .S1 0x3f800000,a5
	mvkh .S1 0x3f800000,a5
	subsp .L1 a5,a4,a4
	extu .S1 a12,24,24,a5
	mvk .S1 201,a6
	cmpeq .L1 a5,a6,a1
	[a1] mvkl .S1 0x3f7fbe77,a4
	[a1] mvkh .S1 0x3f7fbe77,a4
	stw .D1T1 a4,*+a10(8)
; attack in 0.1 ms, release in ms
	extu .S1 a13,22,22,a28
	mvk .S1 5,a5
	cmpltu .L1 a28,a5,a1
	[a1] mv .L1 a5,a28
	mvkl .S1 0x3fd55555,a4
	mvkh .S1 0x3fd55555,a4
	callp .S2 zeit,b3
	stw .D1T1 a6,*+a10(28)
	extu .S1 a14,21,21,a28
	mvk .S1 30,a5
	cmpltu .L1 a28,a5,a1
	[a1] mv .L1 a5,a28
	mvkl .S1 0x3e2aaaab,a4
	mvkh .S1 0x3e2aaaab,a4
	callp .S2 zeit,b3
	add .L1 4,a10,a5
	stw .D1T1 a6,*+a5(28)
; on/off last; switching on cancels a shutdown by the protection
	mv .L1 a11,a1
	[!a1] b .S1 ksfertig
	extu .S1 a14,16,31,a2
	mvkl .S1 kaktiv,a3
	mvkh .S1 kaktiv,a3
	mvk .S1 1,a5
	mvk .S1 0,a6
	stw .D1T1 a2,*+a10(0)
	stw .D1T1 a5,*+a3(0)
	[a2] stw .D1T1 a6,*+a3(8)
ksfertig:
	ldw .D2T1 *++b15(8),a14
	ldw .D2T1 *++b15(8),a13
	ldw .D2T1 *++b15(8),a12
	ldw .D2T1 *++b15(8),a11
	ldw .D2T1 *++b15(8),a10
	ldw .D2T2 *++b15(8),b3
	nop 4
	bnop .S2 b3,5
	.section .kstell,"ax"
; ---- a28 time (integer), a4 = 8 samples in the same unit: x = a4/a28, a6 = 1 - e^-x as a series
zeit:
	stw .D2T2 b3,*b15--(8)
	intsp .L1 a28,a28
	nop 3
	mv .L2X a28,b4
	callp .S2 teile,b3
	mvkl .S1 kreihe,a16
	mvkh .S1 kreihe,a16
	mvk .S1 5,a1
	mvkl .S1 0x3f800000,a5
	mvkh .S1 0x3f800000,a5
	mv .L1 a5,a6
kreih:
	ldw .D1T1 *a16++(4),a7
	mpysp .M1 a6,a4,a6
	nop 3
	mpysp .M1 a6,a7,a6
	nop 3
	subsp .L1 a5,a6,a6
	sub .L1 a1,1,a1
	[a1] b .S1 kreih
	nop 5
	mpysp .M1 a6,a4,a6
	ldw .D2T2 *++b15(8),b3
	nop 4
	bnop .S2 b3,5
	.section .kstell2,"ax"
; ---- instead of Zoom's clearing (memset, a4 area, 512 bytes): zpruef keeps values that carry the mark, zneu always clears
	.globl zpruef
	.globl zneu
zpruef:
	mv .L1 a4,a5
	addk .S1 508,a5
	ldw .D1T1 *+a5(0),a5
	mvkl .S1 KENN,a6
	mvkh .S1 KENN,a6
	nop 2
	cmpeq .L1 a5,a6,a1
	[a1] b .S2 b3
	nop 5
zneu:
	stw .D2T2 b3,*b15--(8)
	stw .D2T1 a10,*b15--(8)
	mv .L1 a4,a10
	mvk .S2 0,b4
	mvk .S1 512,a6
	callp .S2 leere,b3
	mvkl .S1 KENN,a6
	mvkh .S1 KENN,a6
	addk .S1 508,a10
	stw .D1T1 a6,*+a10(0)
	ldw .D2T1 *++b15(8),a10
	ldw .D2T2 *++b15(8),b3
	nop 4
	bnop .S2 b3,5
	.section .fein4,"ax"
; ---- op 24: set one field. Slot = channel + 8*field, extra*128 + value; fields in ftab
o_feld:
	shru .S1 a11,3,a16
	extu .S1 a11,29,29,a11
	shl .S1 a12,7,a18
	add .L1 a18,a13,a18
	mvkl .S1 ftab,a19
	mvkh .S1 ftab,a19
	ldw .D1T1 *+a19[a16],a19
	BASIS a11
	extu .S1 a19,16,16,a20
	extu .S1 a19,11,27,a21
	extu .S1 a19,6,27,a22
	shru .S1 a19,26,a12
	cmpgtu .L1 a18,a20,a1
	[a1] b .S1 naechster
	nop 5
; compressor for the first time: default values
	ldhu .D1T1 *+a17(2),a23
	mvk .S1 6,a16
	cmpltu .L1 a22,a16,a1
	nop 2
	extu .S1 a23,22,22,a23
	cmpeq .L1 0,a23,a2
	and .L1 a1,a2,a1
	mvk .S1 40,a24
	[a1] sth .D1T1 a24,*+a17(0)
	mvk .S1 20580,a24
	[a1] sth .D1T1 a24,*+a17(2)
	mvk .S1 180,a24
	[a1] sth .D1T1 a24,*+a17(4)
; EQ point for the first time: 1016 Hz, 0 dB, Q 1
	mvk .S1 7,a16
	cmpeq .L1 a12,a16,a1
	mvk .S1 8,a16
	cmpeq .L1 a12,a16,a2
	or .L1 a1,a2,a1
	mv .L1 a22,a24
	addk .S1 -18,a24
	extu .S1 a24,28,30,a24
	shl .S1 a24,2,a24
	add .L1 a17,a24,a24
	addk .S1 18,a24
	ldhu .D1T1 *+a24(2),a23
	nop 4
	cmpeq .L1 0,a23,a2
	and .L1 a1,a2,a1
	mvk .S1 14998,a23
	[a1] sth .D1T1 a23,*+a24(2)
	mvk .S1 1016,a23
	[a1] sth .D1T1 a23,*+a24(0)
; insert the field
	add .L1 a17,a22,a27
	ldhu .D1T1 *+a27(0),a23
	lmbd .L1 1,a20,a24
	mvk .S1 -1,a25
	shru .S1 a25,a24,a25
	shl .S1 a25,a21,a25
	and .L1 a23,a25,a24
	sub .L1 a23,a24,a23
	shl .S1 a18,a21,a24
	add .L1 a23,a24,a23
	sth .D1T1 a23,*+a27(0)
	mvk .S1 9,a16
	cmpeq .L1 a12,a16,a1
	[a1] b .S1 fgain
	mvk .S1 2,a16
	cmpltu .L1 a12,a16,a1
	cmpeq .L1 a12,a16,a2
	mv .L1 a11,a4
	mv .L2X a12,b4
	or .L1 1,a15,a15
	[a1] b .S1 fkomp
	[a2] b .S1 fknie
	mvk .S1 6,a16
	cmpgtu .L1 a12,a16,a1
	nop 3
	[!a1] b .S1 feq
	mvk .S1 8,a16
	cmpeq .L1 a12,a16,a1
	mv .L1 a18,a2
	and .L1 a1,a2,a1
	nop 1
	mvkl .S1 kaktiv,a3
	mvkh .S1 kaktiv,a3
	mvk .S1 0,a5
	[a1] stw .D1T1 a5,*+a3(8)
	callp .S2 psetz,b3
	b .S1 naechster
	nop 5
fkomp:
	callp .S2 ksetz,b3
	b .S1 naechster
	nop 5
fknie:
	callp .S2 knsetz,b3
	b .S1 naechster
	nop 5
fgain:
	addk .S1 KOPIE,a27
	b .S1 naechster
	sth .D1T1 a23,*+a27(0)
	nop 4
	.section .text2,"ax"
; ---- op 23: gain of a Zoom band in 0.1 dB (extra*128+value, 0-300, 150 = 0 dB), slot = channel + 8*(0 high, 1 mid, 2 low)
o_db:
	shru .S1 a11,3,a15
	extu .S1 a11,29,29,a11
	shl .S1 a12,7,a16
	add .L1 a16,a13,a10
	mv .L1 a15,a12
	mvk .S1 1,a15
	mvk .S1 301,a19
	cmpltu .L1 a10,a19,a1
	[!a1] b .S1 naechster
	mvk .S1 205,a19
	mpy .M1 a10,a19,a13
	nop 1
	shru .S1 a13,10,a13
	mvk .S1 5,a19
	mpy .M1 a13,a19,a19
	nop 1
	sub .L1 a10,a19,a10
	mv .L1 a10,a2
	shl .S1 a13,2,a19
	[a2] add .L1 a10,a19,a10
	mvk .S1 7,a16         ; lock of the own control slot (channel 8 = slot 8), not of the number in the command
	cmpeq .L1 a11,a16,a16
	add .L1 a11,a16,a4
	callp .S2 eqaus,b3
	cmpeq .L1 1,a4,a1
	[a1] b .S1 naechster
	nop 5
	BASIS a11
	add .L1 a17,a12,a17
	stb .D1T1 a10,*+a17(14)
	mvk .S1 7,a16
	cmpeq .L1 a11,a16,a16
	add .L1 a11,a16,a11
	mvk .S1 5,a16
	cmpgtu .L1 a11,a16,a14
	b .S1 eqstufe
	nop 5
	.align 2
	.globl halbton
halbton:	.word 0x3f800000,0x3f879c7d,0x3f8facd6,0x3f9837f0,0x3fa14518,0x3faadc08,0x3fb504f3,0x3fbfc887,0x3fcb2ff5,0x3fd744fd,0x3fe411f0,0x3ff1a1bf
rate:	.word 1
	.section .feind,"a"
	.align 2
sprung:
	.word o_mute,o_fader,o_master,o_efx,o_send,o_pan,o_eq,o_lowcut,naechster
	.word o_taste,o_dreh,o_typ,o_param,o_szene,o_wort,o_anwenden,naechster,naechster,naechster,naechster,o_byte,naechster
	.word naechster,o_db,o_feld
kreihe:	.word 0x3e2aaaab,0x3e4ccccd,0x3e800000,0x3eaaaaab,0x3f000000
; fields: maximum | shift<<16 | offset<<21 | type<<26 (0 compressor, 1 its switch, 2 knee, 3 low cut, 4 high, 5 mid, 6 low, 7 point, 8 its switch, 9 GAIN target)
	.macro FELD max,schub,ort,art
	.word \max+(\schub<<16)+(\ort<<21)+(\art<<26)
	.endm
ftab:	FELD 201,0,0,0
	FELD 120,8,0,0
	FELD 1000,0,2,0
	FELD 50,10,2,0
	FELD 2000,0,4,0
	FELD 13,11,4,2
	FELD 1,15,4,1
	FELD 20479,0,6,3
	FELD 20479,0,8,6
	FELD 20479,0,10,5
	FELD 20479,0,12,4
	FELD 80,8,16,5
	FELD 20479,0,18,7
	FELD 1,15,18,8
	FELD 300,0,20,7
	FELD 80,9,20,7
	FELD 20479,0,22,7
	FELD 1,15,22,8
	FELD 300,0,24,7
	FELD 80,9,24,7
	FELD 20479,0,26,7
	FELD 1,15,26,8
	FELD 300,0,28,7
	FELD 80,9,28,7
	FELD 16383,0,30,9
