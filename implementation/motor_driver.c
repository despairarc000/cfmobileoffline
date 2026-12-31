/* Test transport for one stable actor per process. The rig writes eight
 * little-endian 32-bit words and receives six. No pointers cross the pipe. */
#include "phase4_callable_abi.h"
#ifndef MOTOR_ARM
#include <stdio.h>
#endif
#include <string.h>

static const pc_scope owner = {1,1,5,1,1};
static pc_port port;
static pc_policy policy;
static pco_bridge bridge;
static uint64_t sequence;

static p4_request request(p4_operation op) {
    return (p4_request){
        .version=P4_ABI_VERSION, .size=sizeof(p4_request), .operation=op, .scope=owner,
        .port=&port, .port_bytes=sizeof port, .policy=&policy, .policy_bytes=sizeof policy,
        .bridge=&bridge, .bridge_bytes=sizeof bridge
    };
}

static void put32(uint8_t *p, uint32_t v) {
    for (unsigned i=0; i<4; ++i) p[i]=(uint8_t)(v>>(8*i));
}

static void put64(uint8_t *p, uint64_t v) {
    put32(p,(uint32_t)v);
    put32(p+4,(uint32_t)(v>>32));
}

static bool invoke(p4_request q, p4_response *r) {
    return p4_call_v1(&q,r)==P4_OK && r->version==P4_ABI_VERSION && r->size==sizeof *r;
}

/* Step: 0, physics clock in ms, route count, four route IDs, urgent flag.
 * Single verified surface in this course. No positive or negative sight. */
static bool step(const uint32_t *in, uint32_t *out) {
    if (in[2]>4 || in[2]>PC_ROUTE_CAP || in[7]>1) return false;
    int64_t now=in[1];
    uint8_t w[PCO_WIRE_BYTES]={0};
    put32(w,PCO_MAGIC);
    w[4]=PCO_VERSION;
    w[6]=PCO_WIRE_BYTES;
    put32(w+8,PCO_UNKNOWN);
    put32(w+16,owner.scene);
    put32(w+20,owner.round);
    put32(w+24,owner.slot);
    put32(w+28,owner.birth);
    put32(w+32,owner.epoch);
    put64(w+40,++sequence);
    put64(w+48,now);
    put64(w+56,UINT64_MAX);
    put64(w+64,now);
    pco_route_view routes={.version=PCO_VERSION, .owner=owner, .revision=sequence,
                           .observed_at=now, .complete=true, .count=in[2]};
    for (unsigned i=0; i<routes.count; ++i) routes.cues[i]=(pc_cue){in[3+i],1};
    p4_request q=request(P4_STEP);
    q.flags=in[7];
    q.now=now;
    q.wire=w;
    q.wire_bytes=sizeof w;
    q.routes=&routes;
    q.route_bytes=sizeof routes;
    p4_response r;
    if (!invoke(q,&r) || !r.step.routes_valid || r.step.observation!=PCO_NO_UPDATE) return false;
    if (r.step.offered) {
        const pc_offer *o=&r.step.offer;
        if (!o->token.serial || o->token.serial>INT32_MAX) return false;
        out[1]=(uint32_t)o->token.serial;
        out[2]=o->goal.cue.id;
        out[3]=o->goal.kind;
    }
    return true;
}

/* Receipt: 1, captured command serial, captured route ID, kind, progress
 * in mm, explicit release bit, measurement time in ms, reserved.
 * Never replace a missing or old serial with the current command. */
static bool receipt(const uint32_t *in, uint32_t *out) {
    if (!in[1] || in[3]>PC_RELEASED || in[5]>1 || in[7]) return false;
    p4_request q=request(P4_POLICY_RECEIPT);
    q.receipt=(pc_receipt){.token={owner,in[1]}, .route={in[2],in[2] ? 1u : 0u},
        .kind=(pc_receipt_kind)in[3], .at=in[6], .along_mm=in[4], .quiet=in[5]!=0};
    p4_response r;
    if (!invoke(q,&r)) return false;
    out[0]=r.value;
    return true;
}

static bool setup_actor(void) {
    const p4_operation setup[]={P4_PORT_INIT,P4_POLICY_INIT,P4_BRIDGE_INIT};
    for (unsigned i=0; i<3; ++i) {
        p4_response r;
        if (!invoke(request(setup[i]),&r) || r.value!=1) return false;
    }
    return true;
}

uint32_t motor_packet(const uint32_t *in, uint32_t *out) {
    static bool initialized;
    if (!initialized) {
        if (!setup_actor()) return 3;
        initialized=true;
    }
    memset(out,0,6*sizeof *out);
    if (in[0]>1 || !(in[0] ? receipt(in,out) : step(in,out))) return 4;
    out[4]=port.phase;
    out[5]=port.stop_count;
    return 0;
}

#ifndef MOTOR_ARM
int main(void) {
    const uint32_t endian=1;
    if (*(const uint8_t *)&endian!=1) return 2;
    for (;;) {
        uint32_t in[8], out[6];
        size_t bytes=fread(in,1,sizeof in,stdin);
        if (!bytes && feof(stdin)) return 0;
        if (bytes!=sizeof in || motor_packet(in,out)!=0) return 4;
        if (fwrite(out,1,sizeof out,stdout)!=sizeof out || fflush(stdout)) return 5;
    }
}
#endif
