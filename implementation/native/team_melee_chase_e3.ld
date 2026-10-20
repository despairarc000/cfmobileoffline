e3_mode_pre_resume = 0x95e31c;
e3_start_resume = 0xd18590;
e3_intercept_resume = 0xd187b4;
e3_frame_resume = 0xa49358;
e3_hud_resume = 0x4fa220;
SECTIONS {
 . = 0x1090200;
 .payload : { *(.entry) *(.text*) *(.rodata*) *(.data*) *(.got*) }
 /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment*) *(.note*) *(.eh_frame*) }
}
