; Version 1.48: reading (C0/4C), adjusting and operating (C0/4D). Label names are German, see ../README.md for a glossary.
; The USB part (UsbTask) only checks commands, puts them into a ring and reports an event.
; They are carried out in the main task of the mixer (table entry c055158c).
	.text
	.nocmp
	.globl _start
	.globl mainhook
; ---------------- USB part; SP+8 setup packet, a0=-30004 ----------------
_start:
	ldhu .D2T2 *+b15(8),b0
	ldhu .D2T2 *+b15(10),b4
	ldhu .D2T2 *+b15(12),b5
	ldhu .D2T1 *+b15(14),a6
	mvk .S2 0x4cc0,b1
	mvk .S2 0x4dc0,b2
	nop 2
	cmpeq .L2 b0,b1,b1
	cmpeq .L2 b0,b2,b2
	[b1] bnop .S2 lesen,5
	[!b2] bnop .S1 ablehnen,5
; ---- adjust: wIndex = op<<8|slot, wValue = aux<<8|value, wLength = 12
	mvk .S1 12,a1
	cmpeq .L1 a6,a1,a1
	shru .S2 b5,8,b6
	mvk .S2 22,b0
	cmpgtu .L2 b0,b6,b0
	mv .L2X a1,b1
	and .L2 b0,b1,b0
	[!b0] bnop .S1 ablehnen,5
	mvkl .S2 grenzen,b7
	mvkh .S2 grenzen,b7
	ldw .D2T2 *+b7[b6],b7
	extu .S2 b5,24,24,b8
	shru .S2 b4,8,b9
	extu .S2 b4,24,24,b2
	nop 1
	extu .S2 b7,24,24,b0
	cmpltu .L2 b2,b0,b0
	extu .S2 b7,16,24,b1
	cmpltu .L2 b9,b1,b1
	and .L2 b0,b1,b0
	extu .S2 b7,8,24,b1
	cmpltu .L2 b8,b1,b1
	and .L2 b0,b1,b0
	[!b0] bnop .S1 ablehnen,5
	mvkl .S1 ring,a10
	mvkh .S1 ring,a10
	ldw .D1T1 *+a10(0),a3
	ldw .D1T1 *+a10(4),a4
	shl .S2 b5,16,b5
	or .L2 b4,b5,b4
	nop 2
	sub .L1 a3,a4,a1
	cmpgtu .L1 8,a1,a1
	[!a1] bnop .S1 ablehnen,5
	and .L1 7,a3,a5
	addaw .D1 a10,a5,a5
	stw .D1T2 b4,*+a5(16)
	add .L1 1,a3,a3
	stw .D1T1 a3,*+a10(0)
	cmpeq .L2 14,b6,b0
	and .L1 3,a3,a1
	[!b0] mvk .S1 0,a1
	[a1] bnop .S1 ohneev,5
	mvkl .S1 0x7f5c8000,a4
	mvkh .S1 0x7f5c8000,a4
	callp .S2 post,b3
ohneev:
	mv .L2X a10,b4
	mvk .S1 12,a6
	bnop .S1 senden,5
; ---- read, as in test version 1
lesen:
	mvk .S2 0x40,b1
	cmpltu .L2 b5,b1,b0
	mvk .S2 0x41,b1
	cmpeq .L2 b5,b1,b2
	or .L2 b0,b2,b0
	sub .L1 a6,1,a1
	mvk .S1 63,a3
	cmpltu .L1 a1,a3,a1
	mv .L2X a1,b1
	and .L2 b0,b1,b0
	[!b0] bnop .S1 ablehnen,5
	mvkh .S2 0xc0400000,b4
	[b2] mvkh .S2 0x11810000,b4
	[b2] mvk .S2 0,b5
	shl .S2 b5,16,b5
	add .L2 b4,b5,b4
senden:
	mvkl .S1 0xc043cf74,a10
	mvkh .S1 0xc043cf74,a10
	mvk .S1 0,a5
	stw .D1T1 a5,*+a10(0)
	stw .D1T1 a5,*+a10(4)
	stw .D1T1 a5,*+a10(8)
	mvkl .S2 0xc048a020,b8
	mvkh .S2 0xc048a020,b8
	mvk .S1 -2,a8
	mvk .S1 128,a4
	mvk .S2 0,b6
	callp .S2 send,b3
	mvk .S1 -30109,a0
	cmpeq .L1 a4,a0,a1
	[a1] mvk .S1 0,a4
	b .S2 done
	nop 5
ablehnen:
	b .S1 reject
	nop 5
; ---------------- main task: a4 = event, b4 = extra ----------------
mainhook:
	mvkl .S1 0x7f5c8000,a1
	mvkh .S1 0x7f5c8000,a1
	cmpeq .L1 a4,a1,a1
	[!a1] b .S1 origevt
	nop 5
	callp .S1 push,a3
	mvkl .S2 ring,b10
	mvkh .S2 ring,b10
	mvk .S1 0,a15
naechster:
	ldw .D2T2 *+b10(0),b0
	ldw .D2T2 *+b10(4),b1
	nop 4
	cmpeq .L2 b0,b1,b0
	[b0] b .S1 fertig
	and .L2 7,b1,b2
	addaw .D2 b10,b2,b2
	ldw .D2T1 *+b2(16),a10
	nop 4
	extu .S1 a10,8,24,a11
	extu .S1 a10,16,24,a12
	extu .S1 a10,24,24,a13
	shru .S2X a10,24,b11
	add .L2 1,b1,b1
	stw .D2T2 b1,*+b10(4)
	cmplt .L2 8,b11,b0
	[b0] mvk .S1 0,a14
	[b0] bnop .S1 verteile,5
	callp .S2 stereomaske,b3
	extu .S1 a4,22,22,a4
	shru .S1 a4,a11,a14
	and .L1 1,a14,a14
	and .L1 1,a11,a1
	and .L1 a14,a1,a1
	[a1] bnop .S1 naechster,5
verteile:
	mvkl .S2 sprung,b4
	mvkh .S2 sprung,b4
	ldw .D2T2 *+b4[b11],b4
	cmpltu .L2 7,b11,b0
	[!b0] or .S1 1,a15,a15
	mv .L1 a11,a4
	mv .L1 a13,a6
	bnop .S2 b4,5
weiter:
	mv .L1 a14,a1
	[!a1] b .S1 naechster
	[a1] b .S1 verteile
	mvk .S1 0,a14
	add .L1 1,a11,a11
	nop 4
; op 0: mute (slot 0-9, 10 effect return, 11 master)
o_mute:
	mvkl .S1 0xc0416330,a3
	mvkh .S1 0xc0416330,a3
	mvk .S1 48,a5
	mpy .M1 a11,a5,a5
	mvk .S1 10,a1
	add .L1 a3,a5,a3
	cmpeq .L1 a11,a1,a1
	[a1] mvkl .S1 0xc041667c,a3
	[a1] mvkh .S1 0xc041667c,a3
	mvk .S1 11,a1
	cmpeq .L1 a11,a1,a1
	[a1] mvkl .S1 0xc0416634,a3
	[a1] mvkh .S1 0xc0416634,a3
	ldw .D1T1 *+a3(0),a3
	mv .L1 a11,a4
	nop 3
	cmpeq .L1 a3,a13,a1
	[a1] bnop .S1 weiter,5
	callp .S2 mutewechsel,b3
	bnop .S1 weiter,5
; op 1: fader (slot, mix)
o_fader:
	mv .L1 a12,a4
	mv .L2X a11,b4
	callp .S2 setfader,b3
	mv .L1 a11,a4
	mv .L2X a12,b4
	mv .L1 a13,a6
	mvk .S2 1,b6
	callp .S2 engfader,b3
	b .S1 weiter
	mvk .S1 3,a15
	nop 4
; op 2: master fader
o_master:
	mv .L1 a13,a4
	callp .S2 setmaster,b3
	mv .L1 a13,a4
	mvk .S2 1,b4
	callp .S2 engmaster,b3
	b .S1 naechster
	mvk .S1 3,a15
	nop 4
; op 3: effect return (mix)
o_efx:
	mv .L1 a12,a4
	mvk .S2 0,b4
	callp .S2 setefx,b3
	callp .S2 modus,b3
	cmpeq .L1 2,a4,a1
	xor .L2X 1,a1,b6
	mvk .S1 0,a4
	mv .L2X a12,b4
	mv .L1 a13,a6
	callp .S2 engefx,b3
	b .S1 naechster
	mvk .S1 3,a15
	nop 4
; op 4: effect send
o_send:
	mvk .S2 0,b4
	callp .S2 setsend,b3
	mv .L1 a11,a4
	mvk .S2 0,b4
	mv .L1 a13,a6
	mvk .S2 1,b6
	callp .S2 engsend,b3
	bnop .S1 weiter,5
; op 5: pan
o_pan:
	mv .L2X a13,b4
	callp .S2 setpan,b3
	mv .L1 a14,a1
	mv .L1 a11,a4
	mv .L2X a13,b4
	mvk .S1 1,a6
	[!a1] bnop .S1 pmono,5
	sub .L1 a4,6,a4
	shru .S1 a4,1,a4
	callp .S2 engpanst,b3
	bnop .S1 naechster,5
pmono:
	callp .S2 engpan,b3
	bnop .S1 naechster,5
; op 6: EQ (aux = band 0 high, 1 mid, 2 low)
o_eq:
; like on the mixer: locked while field +4 of the channel is 1
	callp .S2 eqaus,b3
	cmpeq .L1 1,a4,a1
	[a1] bnop .S1 naechster,5
	mv .L1 a11,a4
	mv .L1 a13,a6
	mv .L2X a12,b4
	callp .S2 seteq,b3
	mv .L1 a11,a4
	mv .L2X a12,b4
	callp .S2 geteq2,b3
	mv .L2X a4,b12
eqeng:
	mv .L2 b12,b6
	mv .L1 a11,a4
	mv .L2X a12,b4
	mv .L1 a13,a6
	callp .S2 engeq,b3
	mv .L1 a14,a1
	[!a1] b .S1 naechster
	[a1] b .S1 eqeng
	mvk .S1 0,a14
	add .L1 1,a11,a11
	nop 4
fertig:
	mv .L1 a15,a1
	[!a1] bnop .S1 ende,5
	callp .S2 encoderled,b3
	extu .S1 a15,30,31,a1
	[!a1] bnop .S1 keinfader,5
	callp .S2 faderled,b3
keinfader:
	callp .S2 szene,b3
ende:
	callp .S1 pop,a3
; ================= more pieces in unused Zoom routines =================
	.section .lc,"ax"
; op 7: low cut, same sequence as the button
o_lowcut:
; like on the mixer: locked while field +4 of the channel is 1
	callp .S2 eqaus,b3
	cmpeq .L1 1,a4,a1
	[a1] b .S1 naechster
	nop 5
	mv .L1 a11,a4
	mv .L1 a13,a6
	mv .L2X a13,b4
	callp .S2 setlc,b3
	mvk .S2 1,b4
	callp .S2 lcmute,b3
	mvk .S1 30,a4
	callp .S2 schlaf,b3
	mv .L1 a11,a4
	mv .L2X a13,b4
	callp .S2 englc,b3
	mv .L1 a14,a1
	[!a1] b .S1 lcmonO
	add .L1 a11,a14,a4
	mv .L2X a13,b4
	nop 3
	callp .S2 englc,b3
lcmonO:
	mvk .S1 10,a4
	callp .S2 schlaf,b3
	mvk .S2 0,b4
	callp .S2 lcmute,b3
	b .S1 naechster
	nop 5
; helper: mute stage of the low cut for a slot and its partner, if any
lcmute:
	mv .L2 b3,b13
	mv .L2 b4,b12
	mv .L1 a11,a4
	mvk .S1 1,a6
	callp .S2 lcstufe,b3
	mv .L1 a14,a1
	add .L1 a11,a14,a4
	mv .L2 b12,b4
	mvk .S1 1,a6
	[!a1] bnop .S1 lcfertig,5
	callp .S2 lcstufe,b3
lcfertig:
	bnop .S2 b13,5
; ---- op 9: button (slot = button code; aux 0 press, 1 release, 2 repeat, 3/4 long, 5 tap)
	.section .taste,"ax"
o_taste:
	mvk .S1 32,a1
	cmpltu .L1 a11,a1,a1
	mvkl .S1 0x3fffffff,a3
	mvkh .S1 0x3fffffff,a3
	[!a1] mvkl .S1 0x007fffe0,a3
	[!a1] mvkh .S1 0x007fffe0,a3
	extu .S1 a11,27,27,a5
	shru .S1 a3,a5,a1
	and .L1 1,a1,a1
	[!a1] b .S1 naechster
	shl .S1 a11,12,a11
	cmpeq .L1 5,a12,a14
	mv .L1 a14,a1
	[a1] mvk .S1 0,a12
	shl .S1 a12,24,a4
	or .L1 a4,a11,a4
	callp .S2 post,b3
	mv .L1 a14,a1
	[!a1] b .S1 naechster
	set .S1 a11,24,24,a4
	nop 4
	callp .S2 post,b3
	b .S1 naechster
	nop 5
; ---- op 10: rotary knob (slot 0 send, 1 pan, 2 high, 3 mid, 4 low, 5 menu; value 64 = no turn)
o_dreh:
	mvk .S1 55,a3
	add .L1 a3,a11,a3
	shl .S1 a3,12,a3
	mvk .S1 64,a5
	sub .L1 a13,a5,a5
	extu .S1 a5,20,20,a5
	or .L1 a3,a5,a4
	set .S1 a4,24,24,a4
	set .S1 a4,26,26,a4
	callp .S2 post,b3
	b .S1 naechster
	nop 5
; ---- op 11: effect type 0-7, op 12: effect value (slot = control 0/1, value = aux*128+value)
	.section .efx,"ax"
o_typ:
	mv .L1 a13,a4
	callp .S2 efxtyp,b3
	mvk .S1 1,a15
	b .S1 seite
	mvk .S1 22,a13
	nop 4
o_param:
	mvkl .S1 0xc0416638,a3
	mvkh .S1 0xc0416638,a3
	ldw .D1T1 *+a3(0),a3
	shl .S1 a12,7,a5
	or .L1 a5,a13,a13
	mvkl .S1 0xc0550b58,a7
	mvkh .S1 0xc0550b58,a7
	mv .L1 a3,a4
	add .L1 a4,a4,a5
	add .L1 a5,a11,a5
	addaw .D1 a5,a5,a3
	sub .L1 a3,a5,a3
	sub .L1 a3,a5,a3
	addaw .D1 a7,a3,a7
	ldw .D1T1 *+a7(4),a5
	ldw .D1T1 *+a7(8),a6
	nop 4
	cmplt .L1 a13,a5,a1
	cmpgt .L1 a13,a6,a2
	or .L1 a1,a2,a1
	[a1] b .S1 naechster
	mv .L2X a11,b4
	mv .L2X a13,b6
	mvk .S1 0,a6
	nop 2
	callp .S2 setparam,b3
	mv .L1 a11,a1
	mvk .S1 0,a4
	mv .L2X a13,b4
	mvk .S1 1,a15
	[a1] bnop .S1 regler2,5
	callp .S2 engparam1,b3
	b .S1 seite
	mvk .S1 23,a13
	nop 4
regler2:
	callp .S2 engparam2,b3
	b .S1 seite
	mvk .S1 23,a13
	nop 4
; ---- op 13: load a stored scene (like RECALL on the mixer)
	.section .sprung,"ax"
o_szene:
	mv .L1 a13,a4
	callp .S2 recall,b3
	b .S1 naechster
	mvk .S1 1,a15
	nop 4
; ---- If the effect page (page 3) is open, its own window redraws: a13 = 22 type (then also 23), 23 values
seite:
	ldh .D2T2 *+b14(892),b0
	mvkl .S1 0xc043062c,a3
	mvkh .S1 0xc043062c,a3
	ldw .D1T1 *+a3(0),a3
	mvk .S2 3,b1
	cmpeq .L2 b0,b1,b0
	mvkl .S1 fenster,a5
	mvkh .S1 fenster,a5
	cmpeq .L1 a3,a5,a1
	mv .L2X a1,b1
	and .L2 b0,b1,b0
	mv .L1 a13,a4
	[!b0] b .S1 naechster
	mvk .S1 0,a6
	mvk .S2 0,b4
	nop 3
	callp .S2 fenster,b3
	mvk .S1 22,a5
	cmpeq .L1 a13,a5,a1
	mvk .S1 23,a13
	[a1] b .S1 seite
	[!a1] b .S1 naechster
	nop 5
; ---- idle: replaces Zoom's empty endless loop and counts the free time meanwhile
	.globl leerlauf
leerlauf:
	mvkl .S2 messb,b4
	mvkh .S2 messb,b4
	mvc .S2 b4,tscl
	mvk .S2 0,b7
	mvk .S2 200,b8
	mvc .S2 tscl,b5
lrunde:
	mvc .S2 tscl,b6
	sub .L2 b6,b5,b9
	mv .L2 b6,b5
	cmpltu .L2 b9,b8,b0
	[b0] add .L2 b7,b9,b7
	stw .D2T2 b6,*+b4(0)
	stw .D2T2 b7,*+b4(4)
	b .S1 lrunde
	nop 5
	.align 2
sprung:
	.word o_mute,o_fader,o_master,o_efx,o_send,o_pan,o_eq,o_lowcut,naechster
	.word o_taste,o_dreh,o_typ,o_param,o_szene,o_wort,o_anwenden,o_komp,naechster,o_eqf,o_peq,o_byte,o_knie
; ---- op 14: scene word into the buffer (slot = number 0-215 in order, value = aux*128+value)
	.section .wort,"ax"
o_wort:
	mvkl .S1 ablage,a3
	mvkh .S1 ablage,a3
	mv .L1 a11,a1
	mvk .S1 0,a0
	[!a1] stw .D1T1 a0,*+a3(0)
	ldw .D1T1 *+a3(0),a5
	shl .S1 a12,7,a13
	extu .S1 a10,24,24,a6
	or .L1 a13,a6,a13
	mvk .S1 255,a6
	cmpeq .L1 a5,a11,a1
	stw .D1T1 a6,*+a3(0)
	[!a1] b .S1 naechster
; number in the table of limits
	mvk .S1 132,a5
	cmpltu .L1 a11,a5,a1
	mvk .S1 171,a6
	mpy .M1 a11,a6,a6
	mvk .S1 12,a4
	[a1] shru .S1 a6,11,a6
	[a1] mpy .M1 a6,a4,a6
	nop 1
	[a1] sub .L1 a11,a6,a4
	mvk .S1 192,a5
	cmpltu .L1 a11,a5,a1
	mvk .S1 179,a5
	[!a1] sub .L1 a11,a5,a4
	mvk .S1 32,a5
	cmpgtu .L1 a4,a5,a1
	[a1] mvk .S1 12,a4
	mvkl .S1 slotgr,a5
	mvkh .S1 slotgr,a5
	ldbu .D1T1 *+a5[a4],a5
	mvk .S1 0,a7
	nop 3
	mvk .S1 83,a6
	cmpeq .L1 a11,a6,a1
	mvk .S1 107,a6
	cmpeq .L1 a11,a6,a2
	[a1] mvk .S1 3,a5
	[a2] mvk .S1 4,a5
	mv .L1 a5,a2
	[a2] b .S1 pruefen
	mvk .S1 195,a6
	sub .L1 a11,a6,a6
	addaw .D1 a6,a6,a8
	sub .L1 a8,a6,a8
	sub .L1 a8,a6,a8
; effect value: Zoom's own limits
	mvkl .S1 0xc0550b58,a9
	mvkh .S1 0xc0550b58,a9
	addaw .D1 a9,a8,a9
	ldw .D1T1 *+a9(4),a7
	ldw .D1T1 *+a9(8),a5
	extu .S1 a13,16,24,a8
	addk .S1 232,a6
	stb .D1T1 a8,*+a3[a6]
	nop 1
	add .L1 1,a5,a5
pruefen:
	cmpltu .L1 a13,a5,a1
	cmpltu .L1 a13,a7,a2
	[!a1] mvk .S1 1,a2
	[a2] b .S1 naechster
	addk .S1 16,a3
	stb .D1T1 a13,*+a3[a11]
	subaw .D1 a3,4,a3
	add .L1 1,a11,a4
	nop 1
	b .S1 naechster
	stw .D1T1 a4,*+a3(0)
	nop 4
; ---- op 15: check the buffer and take it over as the current scene (same sequence as Zoom's mixer reset)
	.section .anw,"ax"
o_anwenden:
	mvkl .S1 ablage,a10
	mvkh .S1 ablage,a10
	ldw .D1T1 *+a10(0),a3
	mvk .S1 216,a5
	mvk .S1 0,a0
	stw .D1T1 a0,*+a10(0)
	nop 1
	cmpeq .L1 a3,a5,a1
	[!a1] b .S1 naechster
	addk .S1 16,a10
	mvkl .S1 0xc0416330,a6
	mvkh .S1 0xc0416330,a6
	mvk .S1 0,a4
	nop 1
kopie:
	mvk .S1 195,a7
	sub .L1 a4,a7,a7
	mvk .S1 16,a8
	cmpltu .L1 a7,a8,a1
	mvk .S1 216,a8
	add .L1 a7,a8,a7
	[!a1] mvk .S1 0,a9
	[a1] ldbu .D1T1 *+a10[a7],a9
	ldbu .D1T1 *+a10[a4],a8
	add .L1 1,a4,a4
	cmpltu .L1 a4,a5,a1
	nop 1
	shl .S1 a9,8,a9
	or .L1 a8,a9,a8
	stw .D1T1 a8,*a6++(4)
	[a1] b .S1 kopie
	nop 5
	mvk .S1 7,a4
	mvk .S2 3,b4
	mvk .S1 16,a6
	callp .S2 szlampe,b3
	mvk .S1 1,a4
	mvk .S2 1,b4
	callp .S2 rampe,b3
	mvk .S1 20,a4
	callp .S2 schlaf,b3
	callp .S2 allesan,b3
	mvk .S1 0,a4
	mvk .S2 1,b4
	callp .S2 rampe,b3
	mvk .S1 7,a4
	callp .S2 szenennr,b3
	callp .S2 szkeine,b3
	b .S1 seite
	mvk .S1 1,a15
	mvk .S1 22,a13
	nop 3
; ---- timing of the audio processing (software interrupt c04c452c): table entries 4 (start) and 5 (end)
; c04b19f0 start, +4 block distance, +8 sum of durations, +c count; c04b1a08 running, c04b1a0c last maximum (per 1024 blocks)
	.section .mess,"ax"
	.globl tonan
	.globl tonaus
tonan:
	mvc .S2 tscl,b16
	mvkl .S1 0xc04b19f0,a16
	mvkh .S1 0xc04b19f0,a16
	ldw .D1T1 *+a16(0),a17
	stw .D1T2 b16,*+a16(0)
	mvkl .S2 0xc050700c,b17
	mvkh .S2 0xc050700c,b17
	mv .L1X b16,a18
	b .S2 b17
	sub .L1 a18,a17,a17
	stw .D1T1 a17,*+a16(4)
	nop 3
tonaus:
	mvc .S2 tscl,b16
	mvkl .S1 0xc04b19f0,a3
	mvkh .S1 0xc04b19f0,a3
	ldw .D1T1 *+a3(0),a4
	ldw .D1T1 *+a3(8),a5
	ldw .D1T1 *+a3(12),a6
	ldw .D1T1 *+a3(24),a7
	mv .L1X b16,a8
	nop 1
	sub .L1 a8,a4,a4
	add .L1 a5,a4,a5
	add .L1 1,a6,a6
	stw .D1T1 a5,*+a3(8)
	stw .D1T1 a6,*+a3(12)
	cmpgtu .L1 a4,a7,a1
	[a1] mv .L1 a4,a7
	extu .S1 a6,22,22,a1
	[!a1] stw .D1T1 a7,*+a3(28)
	[!a1] mvk .S1 0,a7
	stw .D1T1 a7,*+a3(24)
	mvkl .S2 schutz,b5
	mvkh .S2 schutz,b5
	b .S2 b5
	nop 5
	.include "komp.s"
	.include "neu.s"
	.include "acht.s"
	.include "peq.s"
; ---------------- data ----------------
	.section .tab,"a"
	.align 2
	.globl messb
	.globl ablage
messb:	.word 0,0,0,0
ablage:	.word 0,0,0,0
	.space 216
	.space 16
; limits per op: 0x00 | slots | aux | values (number of each)
grenzen:
	.word 0x000c0102,0x000a0480,0x00010180,0x00010480,0x000a013d,0x000a0161,0x000a033d,0x000a0102,0x00010101
	.word 0x00370601,0x00060180,0x00010108,0x00020880,0x00010107,0x00d80880,0x00010101,0x00080680,0,0x00080579,0x00080c79,0x00801010,0x0008010d
