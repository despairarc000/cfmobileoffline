ENTRY(e2_visible_entry)
e2_visible_resume = 0xcc97d8;
e2_post_resume = 0xcc97f8;
e2_start_resume = 0xcc8b44;
SECTIONS {
  . = 0xf60040;
  .payload : { *(.entry) *(.text*) *(.rodata*) }
  /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment*) *(.note*) }
}
