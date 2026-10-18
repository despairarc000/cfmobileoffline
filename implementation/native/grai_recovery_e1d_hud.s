@ E1D optional GR score-label diagnostic. No retained managed pointers.
push {r0-r9, r12, lr}
vpush {d0-d7}
sub sp, sp, #128
adr r7, state_delta
ldr r8, [r7]
add r7, r7, r8
mov r0, #0
bl 0x431430
mov r6, r0
vmov s0, r6
vldr s2, [r7, #4]
vcmpe.f32 s0, s2
vmrs APSR_nzcv, fpscr
blt hud_finish
vmov.f32 s2, #0.5
vadd.f32 s0, s0, s2
vstr s0, [r7, #4]
adr r0, gr_delta
ldr r1, [r0]
add r0, r0, r1
ldr r0, [r0]
cmp r0, #0
beq hud_finish
ldr r0, [r0]
cmp r0, #0
beq hud_finish
tst r0, #1
bne hud_finish
ldr r0, [r0, #0x5c]
cmp r0, #0
beq hud_finish
ldr r4, [r0]
cmp r4, #0
beq hud_finish
mov r0, r4
mov r1, #0
bl 0x579c60
cmp r0, #0
beq hud_finish
ldr r5, [r4, #0x20]
cmp r5, #0
beq hud_finish
mov r0, r5
mov r1, #0
bl 0x579c60
cmp r0, #0
beq hud_finish
@ A null/destroyed manager or label is never invoked.
mov r0, r5
mov r1, #1
mov r2, #0
bl 0xb5e0cc
mov r0, r5
mov r1, #1
mov r2, #0
bl 0xb5e4c0
mov r0, r5
mov r1, #1
mov r2, #0
bl 0xb5e550
adr r0, suffix
mov r1, sp
mov r2, #59
copy_suffix:
ldrb r3, [r0], #1
strb r3, [r1], #1
subs r2, r2, #1
bne copy_suffix
ldr r8, [r7]
add r0, sp, #37
adr r1, divisors
mov r2, #6
digit_loop:
ldr r3, [r1], #4
mov r9, #48
subtract_digit:
cmp r8, r3
blo digit_done
sub r8, r8, r3
add r9, r9, #1
b subtract_digit
digit_done:
strb r9, [r0], #1
subs r2, r2, #1
bne digit_loop
@ Keep original score formatting. New strings are local stack/register roots.
add r0, r4, #0x24
mov r1, #0
bl 0x65e66c
mov r6, r0
mov r0, sp
bl 0x1dad84
mov r1, r0
mov r0, r6
mov r2, #0
bl 0x9a8360
mov r1, r0
mov r0, r5
mov r2, #0
bl 0xb5dfd4
hud_finish:
add sp, sp, #128
vpop {d0-d7}
pop {r0-r9, r12, lr}
@ Replay original grAI.add push and resume its unmodified prologue.
push {r4-r10, fp, lr}
b 0xcc984c
state_delta: .word 0x11f374
gr_delta: .word 0x9ab74
divisors: .word 100000, 10000, 1000, 100, 10, 1
suffix: .byte 10,60,115,105,122,101,61,50,50,62,60,99,111,108,111,114,61,35,48,48,102,102,48,48,62,69,49,32,79,78,10,82,69,84,82,89,32,48,48,48,48,48,48,60,47,99,111,108,111,114,62,60,47,115,105,122,101,62,0
