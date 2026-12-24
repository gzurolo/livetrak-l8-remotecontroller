ENTRY(_start)
worte = 0xc0416694;
ksave = 0xc04b7800;
SECTIONS {
 .haken 0x80005460 : { *(.haken) }
 .bruecke 0x80008fe0 : { *(.bruecke) }
 .anw 0xc044ce00 : { *(.anw) }
 .wort 0xc044d1e0 : { *(.wort) }
 .mess 0xc044d300 : { *(.mess) }
 .sprung 0xc0484c00 : { *(.sprung) }
 .schutz 0xc049ca80 : { *(.schutz) }
 .prec 0xc0484d80 : { *(.prec) }
 .pdaten 0xc04a4b80 : { *(.pdaten) }
 .peq 0xc04c6a60 : { *(.peq) }
 .pvier 0xc04c6cc0 : { *(.pvier) }
 .psetz 0xc0471740 : { *(.psetz) }
 .pzwei 0xc04bb700 : { *(.pzwei) }
 .pdrei 0xc04502a0 : { *(.pdrei) }
 .kstell2 0xc049cb20 : { *(.kstell2) }
 .kstell 0xc04a26c0 : { *(.kstell) }
 .neu 0xc046a7a0 : { *(.neu) }
 .text2 0xc04811e0 : { *(.text2) }
 .taste 0xc04a4560 : { *(.taste) }
 .efx 0xc04a9080 : { *(.efx) }
 .tab 0xc04b1a00 : { *(.tab) }
 .kdaten 0xc04b1b80 : { *(.kdaten) }
 .kein 0xc04b2340 : { *(.kein) }
 .text 0xc04ba7c0 : { *(.text) }
 .kwert 0xc04be300 : { *(.kwert) }
 .komp 0xc04dc3e0 : { *(.komp) }
 .kzeit 0xc044cee0 : { *(.kzeit) }
 .lc 0xc04e2100 : { *(.lc) }
 .fein 0xc044bba0 : { *(.fein) }
 .fein2 0xc04e1d60 : { *(.fein2) }
 .fein4 0xc04d0220 : { *(.fein4) }
 .feind 0xc04e1f80 : { *(.feind) }
 /DISCARD/ : { *(.c6xabi.attributes) *(.data) *(.bss) }
}
