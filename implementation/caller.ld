ENTRY(arm_callable_probe)
SECTIONS { . = 0x10000; .text : { *(.text*) } .rodata : { *(.rodata*) } .ARM.exidx : { *(.ARM.exidx*) } .data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } }
