; Private original authored diagnostic fixture, no vendor instruction dump.

 start:
 push {r0-r12,lr}
 mrs r0, apsr
 vmrs r1, fpscr
 push {r0,r1}
 vpush {d0-d15}
 vpush {d16-d31}
 adr r4,start
 add r4,r4,#0x4000
 ldrex r5,[r4]
 cmp r5,#0
 bne occupied
 mov r5,#1
 
 strex r6,r5,[r4]
 cmp r6,#0
 bne restore
 mov r0,#4
 adr r1,tag
 adr r2,msg
 bl 0x106098
 b restore
 occupied:
 clrex
 restore:
 vpop {d16-d31}
 vpop {d0-d15}
 pop {r0,r1}
 vmsr fpscr,r1
 msr APSR_nzcvqg,r0
 pop {r0-r12,lr}
 push {r4,r5,r6,r10,r11,lr}
 b 0xd187b4
 .align 2
 tag: .asciz "HostObserver"
 .align 2
 msg: .asciz "entry-v1"
 