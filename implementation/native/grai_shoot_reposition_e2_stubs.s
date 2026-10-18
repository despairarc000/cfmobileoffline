.syntax unified
.arm
.section .entry,"ax",%progbits
.global e2_visible_entry
.type e2_visible_entry,%function
e2_visible_entry:
    push {r0-r12, lr}
    vpush {d0-d7}
    adr r1, e2_visible_entry
    movw r2, #0x0040
    movt r2, #0x00f6
    sub r1, r1, r2
    ldr r2, [r10, #0x40]
    ldrb r3, [r10, #0x54]
    cmp r3, #0
    beq visible_target_ready
    ldr r2, [r9]
    ldr r2, [r2, #0x5c]
    ldr r2, [r2]
    ldr r2, [r2, #0x18]
visible_target_ready:
    mov r0, r10
    blx e2_visible
    vpop {d0-d7}
    pop {r0-r12, lr}
    b e2_visible_resume
.global e2_post_entry
.type e2_post_entry,%function
e2_post_entry:
    push {r0-r12, lr}
    vpush {d0-d7}
    adr r1, e2_visible_entry
    movw r2, #0x0040
    movt r2, #0x00f6
    sub r1, r1, r2
    mov r0, r10
    blx e2_post
    vpop {d0-d7}
    pop {r0-r12, lr}
    sub sp, fp, #0x28
    b e2_post_resume
.global e2_start_entry
.type e2_start_entry,%function
e2_start_entry:
    push {r0-r12, lr}
    vpush {d0-d7}
    adr r1, e2_visible_entry
    movw r2, #0x0040
    movt r2, #0x00f6
    sub r1, r1, r2
    blx e2_start
    vpop {d0-d7}
    pop {r0-r12, lr}
    push {r4-r10, fp, lr}
    b e2_start_resume
