@ E1: extend the existing per-bot wander scheduler to stationary, non-arrived bots.
@ Enter in ARM state from grAI.Update+0x438, with sl = this and original frame intact.
@ Preserve caller registers and VFP scratch; no managed allocation or new object fields.
push {r0-r9, r12, lr}
vpush {d0-d7}
sub sp, sp, #16
mov r4, sl
ldr r5, [r4, #0x0c]
ldrb r0, [r4, #0x24]
cmp r0, #0
bne reset_watch
ldrb r0, [r4, #0x25]
cmp r0, #0
bne reset_watch
ldrb r0, [r4, #0x3c]
cmp r0, #0
beq reset_watch
mov r0, r5
mov r1, #0
bl 0xcc5804
cmp r0, #0
bne reset_watch
mov r0, sp
mov r1, r5
mov r2, #0
bl 0xcc56dc
vldr s0, [sp]
vldr s2, [sp, #4]
vldr s4, [sp, #8]
vmul.f32 s0, s0, s0
vmla.f32 s0, s2, s2
vmla.f32 s0, s4, s4
vcmp.f32 s0, #0.0
vmrs APSR_nzcv, fpscr
bne reset_watch
mov r0, #0
bl 0x431430
mov r6, r0
ldrb r0, [r4, #0x15]
cmp r0, #0
beq arm_watch
vmov s0, r6
vldr s2, [r4, #0x18]
vcmpe.f32 s0, s2
vmrs APSR_nzcv, fpscr
ble finish
mov r0, r4
mov r1, #0
bl 0xcc9cec

adr r7, state_delta
ldr r8, [r7]
add r7, r7, r8
ldr r8, [r7]
movw r9, #16959
movt r9, #15
cmp r8, r9
addlo r8, r8, #1
str r8, [r7]
arm_watch:
vmov s0, r6
vmov.f32 s2, #2.0
vadd.f32 s0, s0, s2
vstr s0, [r4, #0x18]
mov r0, #1
strb r0, [r4, #0x15]
b finish
reset_watch:
mov r0, #0
strb r0, [r4, #0x15]
finish:
add sp, sp, #16
vpop {d0-d7}
pop {r0-r9, r12, lr}
@ Replay the displaced instruction and resume the original controller.
ldr r5, [sl, #0x0c]
b 0xcc952c

state_delta: .word 0x11f7ac
