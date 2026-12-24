; ================= Version 1.49: fine values =================
; The coarse step stays where it was, with a fine value next to it. 0 = no fine value, then everything is calculated as in 1.48 (old scenes).
; "worte" +16*channel: 7 attack + 0.1 ms per unit, 13 release + 1 ms (from step 12 on: 2 ms) per unit, 14 ratio in tenths 10-200, 15 makeup + 0.1 dB (1-4)
; "worte" +352+20*channel: frequency in Hz (16 bit) low cut, low, mid, high, point 1-3; +14 gain high, mid, low, point 1-3: 4*step + tenths (1-4), only valid while the step matches
	.macro ADR            ; a17 = worte+16*channel, a29 = offset -> a27
	mvkl .S1 worte,a28
	mvkh .S1 worte,a28
	sub .L1 a17,a28,a27
	shru .S1 a27,2,a30
	add .L1 a27,a30,a27
	add .L1 a27,a28,a27
	addk .S1 352,a27
	add .L1 a27,a29,a27
	.endm
	.macro BASIS k        ; channel \k -> a17
	shl .S1 \k,4,a29
	mvkl .S1 worte,a17
	mvkh .S1 worte,a17
	add .L1 a17,a29,a17
	.endm
	.section .fein,"ax"
; ---- a27 = address of the Hz number, a20 step, a21 base value (step 1 = 20 Hz) -> a22; without a valid Hz number as before
hakhz:
	mvk .S1 6,a29
	[a1] mvk .S1 2,a29
	[a2] mvk .S1 4,a29
hzadr:
	ADR
feinhz:
	ldhu .D1T1 *+a27(0),a28
	mvk .S1 20460,a29
	nop 4
	addk .S1 -20,a28
	cmpltu .L1 a28,a29,a30
	mv .L2X a30,b0
	[!b0] b .S2 wandel
	nop 5
	addk .S1 20,a28
	intsp .L1 a28,a28
	mvkl .S1 0x3d4ccccd,a29
	mvkh .S1 0x3d4ccccd,a29
	mpysp .M1 a21,a29,a29
	nop 3
	mpysp .M1 a28,a29,a22
	b .S2 b3
	nop 5
lchz:
	mvk .S1 0,a29
	b .S1 hzadr
	nop 5
; ---- EQ point b11 of channel a14
phz:
	BASIS a14
	mv .L1X b11,a29
	add .L1 a29,a29,a29
	addk .S1 8,a29
	b .S1 hzadr
	nop 5
; ---- gain of the EQ point, a1 = on
pdb:
	[!a1] b .S2 b3
	BASIS a14
	mv .L1X b11,a29
	addk .S1 17,a29
	ADR
	mv .L1X b11,a29
	shl .S1 a29,2,a29
	add .L1 a11,a29,a29
	ldbu .D1T1 *+a29(2),a30
	ldbu .D1T1 *+a27(0),a28
	mvk .S1 60,a29
	nop 3
	cmpltu .L1 a30,a29,a1
	shl .S1 a30,2,a31
	sub .L1 a28,a31,a28
	sub .L1 a28,1,a31
	mvk .S1 4,a29
	cmpltu .L1 a31,a29,a2
	and .L1 a1,a2,a1
	[!a1] b .S2 b3
	mpy .M1 a30,a29,a31
	addk .S1 -150,a28
	add .L1 a31,a30,a31
	nop 2
	add .L1 a28,a31,a28
	intsp .L1 a28,a28
	mvkl .S1 0x3dcccccd,a29
	mvkh .S1 0x3dcccccd,a29
	nop 1
	mpysp .M1 a28,a29,a28
	nop 3
	stw .D2T1 a28,*+b15(32)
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
	ADR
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
	addk .S1 14,a12
	mv .L1 a12,a29
	addk .S1 -14,a12
	ADR
	mvk .S1 0,a28
	b .S2 b29
	stb .D1T1 a28,*+a27(0)
	nop 4
; ---- op 18 and 19: coarse step, the fine value is dropped
o_fgrob:
	mvk .S1 4,a16
	cmpltu .L1 a12,a16,a1
	[!a1] b .S1 o_eqf
	BASIS a11
	add .L1 a12,a12,a29
	ADR
	mvk .S1 0,a18
	sth .D1T1 a18,*+a27(0)
	b .S1 o_eqf
	nop 5
o_pgrob:
	BASIS a11
	extu .S1 a12,30,30,a19
	cmpeq .L1 1,a19,a1
	cmpeq .L1 2,a19,a2
	mvk .S1 61,a16
	cmpltu .L1 a13,a16,a16
	and .L1 a2,a16,a2
	shru .S1 a12,2,a19
	mvk .S1 17,a29
	add .L1 a19,a29,a29
	[a1] add .L1 a19,a19,a29
	[a1] addk .S1 8,a29
	ADR
	mvk .S1 0,a18
	[a1] sth .D1T1 a18,*+a27(0)
	[a2] stb .D1T1 a18,*+a27(0)
	b .S1 o_peq
	nop 5
	.section .fein2,"ax"
; ---- set a compressor value (a11 channel, a12 number, a13 step), then add the fine value
kfein:
	stw .D2T2 b3,*b15--(8)
	callp .S2 kstelle,b3
	BASIS a11
	mvkl .S1 kfort,a16
	mvkh .S1 kfort,a16
	ldbu .D1T1 *+a16[a12],a1
	mvkl .S1 kgrenz,a16
	mvkh .S1 kgrenz,a16
	ldbu .D1T1 *+a16[a12],a16
	ldbu .D1T1 *+a17(0),a18
	add .L1 a17,a1,a19
	ldbu .D1T1 *+a19(0),a28
	[!a1] b .S1 kfende
	mvk .S1 36,a30
	mpy .M1 a11,a30,a30
	cmpltu .L1 a13,a16,a2
	extu .S1 a18,24,31,a18
	and .L1 a2,a18,a1
	[!a1] b .S1 kfende
	nop 5
	mv .L1 a28,a2
	[!a2] b .S1 kfende
	mvkl .S1 kstand,a31
	mvkh .S1 kstand,a31
	add .L1 a31,a30,a31
	nop 4
	mvk .S1 3,a16
	cmpeq .L1 a12,a16,a1
	cmpgtu .L1 a12,a16,a2
	[a1] b .S1 kfauf
	nop 5
	[a2] b .S1 kfzeit
	nop 5
; ratio: 1 - 10/tenths
	mvk .S1 10,a16
	sub .L1 a28,a16,a16
	mvk .S1 191,a18
	cmpltu .L1 a16,a18,a1
	[!a1] b .S1 kfende
	nop 5
	stw .D2T1 a31,*+b15(4)
	intsp .L1 a28,a28
	mvkl .S1 0x41200000,a4
	mvkh .S1 0x41200000,a4
	nop 1
	mv .L2X a28,b4
	callp .S2 teile,b3
	mvkl .S1 0x3f800000,a5
	mvkh .S1 0x3f800000,a5
	ldw .D2T1 *+b15(4),a31
	subsp .L1 a5,a4,a4
	nop 4
	b .S1 kfende
	stw .D1T1 a4,*+a31(8)
	nop 4
; makeup: (5*step + tenths) * 0.1 dB in octaves
kfauf:
	mvk .S1 5,a16
	cmpltu .L1 a28,a16,a1
	[!a1] b .S1 kfende
	mpy .M1 a13,a16,a16
	nop 1
	add .L1 a16,a28,a28
	intsp .L1 a28,a28
	nop 1
	nop 2
	mvkl .S1 0x3c8810f1,a16
	mvkh .S1 0x3c8810f1,a16
	mpysp .M1 a28,a16,a28
	nop 3
	b .S1 kfende
	stw .D1T1 a28,*+a31(12)
	nop 4
; attack, release: x = 8 samples / time, value = 1 - e^-x as a series
kfzeit:
	mvk .S1 4,a16
	sub .L1 a12,a16,a1
	mvk .S1 11,a18
	cmpgtu .L1 a13,a18,a2
	and .L1 a1,a2,a2
	[a2] add .L1 a28,a28,a28
	mv .L1 a13,a19
	[a1] addk .S1 16,a19
	mvkl .S1 kms,a16
	mvkh .S1 kms,a16
	ldhu .D1T1 *+a16[a19],a19
	addaw .D1 a31,a12,a31
	stw .D2T1 a31,*+b15(4)
	mvkl .S1 0x3fd55555,a4
	mvkh .S1 0x3fd55555,a4
	[a1] mvkl .S1 0x3e2aaaab,a4
	[a1] mvkh .S1 0x3e2aaaab,a4
	add .L1 a19,a28,a28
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
	ldw .D2T1 *+b15(4),a31
	nop 4
	stw .D1T1 a6,*+a31(12)
kfende:
	ldw .D2T2 *++b15(8),b3
	nop 4
	bnop .S2 b3,5
	.section .fein4,"ax"
; ---- op 22: frequency in Hz (extra*128+value, 20-20479), slot = channel + 8*(0 low cut, 1 low, 2 mid, 3 high, 4-6 point); the nearest step is kept along with it
o_hz:
	shru .S1 a11,3,a15
	extu .S1 a11,29,29,a11
	shl .S1 a12,7,a16
	add .L1 a16,a13,a18
	mvk .S1 20,a19
	cmpltu .L1 a18,a19,a1
	[a1] b .S1 fnichts
	BASIS a11
	add .L1 a15,a15,a29
	ADR
	sth .D1T1 a18,*+a27(0)
	intsp .L1 a18,a18
	mvkl .S1 0x3d52cd15,a19       ; 2^(1/24)/20
	mvkh .S1 0x3d52cd15,a19
	nop 1
	mpysp .M1 a18,a19,a18
	nop 3
	shru .S1 a18,23,a19
	addk .S1 -127,a19
	mvk .S1 12,a20
	mpy .M1 a19,a20,a13
	extu .S1 a18,9,9,a18
	set .S1 a18,23,29,a18
	mvkl .S1 halbton,a16
	mvkh .S1 halbton,a16
	mvk .S1 12,a1
hzstufe:
	ldw .D1T1 *a16++(4),a20
	nop 4
	cmpgtu .L1 a20,a18,a2
	[!a2] add .L1 1,a13,a13
	sub .L1 a1,1,a1
	[a1] b .S1 hzstufe
	nop 5
	mvk .S1 120,a16
	cmpgtu .L1 a13,a16,a1
	[a1] mv .L1 a16,a13
	mvk .S1 4,a16
	cmpltu .L1 a15,a16,a1
	mv .L1 a15,a12
	[a1] b .S1 o_eqf
	mvk .S1 1,a15
	sub .L1 a12,a16,a16
	[!a1] shl .S1 a16,2,a12
	[!a1] add .L1 1,a12,a12
	nop 1
	b .S1 o_peq
	nop 5
fnichts:
	mvk .S1 1,a15
	b .S1 naechster
	nop 5
; ---- op 23: gain in 0.1 dB (extra*128+value, 0-300, 150 = 0 dB), slot = channel + 8*(0 high, 1 mid, 2 low, 3-5 point)
o_db:
	shru .S1 a11,3,a15
	extu .S1 a11,29,29,a11
	shl .S1 a12,7,a16
	add .L1 a16,a13,a10
	mvk .S1 301,a19
	cmpltu .L1 a10,a19,a1
	[!a1] b .S1 fnichts
	mvk .S1 205,a19
	mpy .M1 a10,a19,a13
	nop 1
	shru .S1 a13,10,a13
	mvk .S1 5,a19
	mpy .M1 a13,a19,a19
	mvk .S1 3,a16
	cmpltu .L1 a15,a16,a1
	sub .L1 a10,a19,a10
	mv .L1 a10,a2
	shl .S1 a13,2,a19
	[a2] add .L1 a10,a19,a10
	[!a1] b .S1 dbpunkt
	nop 5
	mvk .S1 7,a16         ; lock of the own control slot (channel 8 = slot 8), not of the number in the command
	cmpeq .L1 a11,a16,a16
	add .L1 a11,a16,a4
	callp .S2 eqaus,b3
	cmpeq .L1 1,a4,a1
	[a1] b .S1 fnichts
	nop 5
dbpunkt:
	BASIS a11
	mvk .S1 14,a29
	add .L1 a15,a29,a29
	ADR
	stb .D1T1 a10,*+a27(0)
	mvk .S1 3,a16
	cmpltu .L1 a15,a16,a1
	mv .L1 a15,a12
	sub .L1 a12,a16,a16
	[!a1] shl .S1 a16,2,a12
	[!a1] add .L1 2,a12,a12
	mvk .S1 1,a15
	[!a1] b .S1 o_peq
	nop 5
	mvk .S1 7,a16
	cmpeq .L1 a11,a16,a16
	add .L1 a11,a16,a11
	mvk .S1 5,a16
	cmpgtu .L1 a11,a16,a14
	b .S1 eqstufe
	nop 5
; ---- op 24: compressor fine, slot = channel + 8*number (2 ratio, 3 makeup, 4 attack, 5 release), extra = step, value = fine value
o_kfein:
	mv .L1 a13,a18
	mv .L1 a12,a13
	shru .S1 a11,3,a12
	extu .S1 a11,29,29,a11
	b .S1 kfsetz
	nop 5
; ---- op 16: coarse step, the fine value is dropped
o_kgrob:
	mvk .S1 0,a18
kfsetz:
	mvkl .S1 kfort,a16
	mvkh .S1 kfort,a16
	ldbu .D1T1 *+a16[a12],a1
	mvkl .S1 kgrenz,a16
	mvkh .S1 kgrenz,a16
	ldbu .D1T1 *+a16[a12],a16
	BASIS a11
	nop 1
	cmpltu .L1 a13,a16,a2
	[!a2] b .S1 naechster
	add .L1 a17,a1,a17
	nop 4
	[a1] stb .D1T1 a18,*+a17(0)
	b .S1 o_komp
	nop 5
	.section .feind,"a"
	.align 2
sprung:
	.word o_mute,o_fader,o_master,o_efx,o_send,o_pan,o_eq,o_lowcut,naechster
	.word o_taste,o_dreh,o_typ,o_param,o_szene,o_wort,o_anwenden,o_kgrob,naechster,o_fgrob,o_pgrob,o_byte,o_knie
	.word o_hz,o_db,o_kfein
kreihe:	.word 0x3e2aaaab,0x3e4ccccd,0x3e800000,0x3eaaaaab,0x3f000000
; times of the steps: attack in 0.1 ms, release in ms
kms:	.short 5,10,15,20,30,40,50,70,100,150,200,300,400,600,800,1000
	.short 30,40,60,80,110,145,180,220,300,440,600,800,1000,1300,1600,2000
kfort:	.byte 0,0,14,15,7,13,0,0
