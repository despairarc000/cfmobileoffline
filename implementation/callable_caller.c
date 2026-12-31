#include "phase4_callable_abi.h"
#include "string.h"

/* This independent caller fixture contains its own mutable test state only.
 * No policy or bridge implementation is linked into this caller. */
typedef struct {p4_call_fn entry;const uint8_t *shown,*hidden,*mixed;uint32_t *out;} caller_args;
static p4_call_fn api;
static uint32_t unexpected;
static p4_request req(uint32_t op){return (p4_request){.version=P4_ABI_VERSION,.size=sizeof(p4_request),.operation=op};}
static p4_response invoke(p4_request q){
    p4_response r={0};
    if(api(&q,&r)!=P4_OK||r.version!=P4_ABI_VERSION||r.size!=sizeof r)unexpected++;
    return r;
}
#define PORT(Q,P) do{(Q).port=P;(Q).port_bytes=sizeof *(P);}while(0)
#define POLICY(Q,P) do{(Q).policy=P;(Q).policy_bytes=sizeof *(P);}while(0)
#define BRIDGE(Q,P) do{(Q).bridge=P;(Q).bridge_bytes=sizeof *(P);}while(0)
static void wrap_port_init(pc_port *p,pc_scope s){
    memset(p,0,sizeof *p);p4_request q=req(P4_PORT_INIT);PORT(q,p);q.scope=s;(void)invoke(q);
}
static bool wrap_policy_init(pc_policy *b,pc_port *p,pc_scope s){
    memset(b,0,sizeof *b);p4_request q=req(P4_POLICY_INIT);PORT(q,p);POLICY(q,b);q.scope=s;return invoke(q).value!=0;
}
static bool wrap_bridge_init(pco_bridge *a,const pc_policy *b,const pc_port *p){
    memset(a,0,sizeof *a);p4_request q=req(P4_BRIDGE_INIT);q.port=(pc_port*)p;q.port_bytes=sizeof *p;
    q.policy=(pc_policy*)b;q.policy_bytes=sizeof *b;BRIDGE(q,a);return invoke(q).value!=0;
}
static bool wrap_target_bind(pco_bridge *a,pc_track t){p4_request q=req(P4_TARGET_BIND);BRIDGE(q,a);q.target=t;return invoke(q).value!=0;}
static pco_step_result wrap_step(pco_bridge *a,pc_policy *b,pc_port *p,const uint8_t *wire,size_t n,int64_t now,const pco_route_view *r,bool urgent){
    p4_request q=req(P4_STEP);BRIDGE(q,a);POLICY(q,b);PORT(q,p);q.wire=wire;q.wire_bytes=(uint32_t)n;q.now=now;q.routes=r;
    q.route_bytes=r?sizeof *r:0;q.flags=urgent?1:0;
    return invoke(q).step;
}
static pc_result wrap_policy_receipt(pc_policy *b,pc_port *p,pc_receipt r){
    p4_request q=req(P4_POLICY_RECEIPT);POLICY(q,b);PORT(q,p);q.receipt=r;return (pc_result)invoke(q).value;
}
static pc_result wrap_port_receipt(pc_port *p,pc_receipt r){p4_request q=req(P4_PORT_RECEIPT);PORT(q,p);q.receipt=r;return (pc_result)invoke(q).value;}
static void wrap_end(pc_policy *b,pc_port *p){p4_request q=req(P4_END);POLICY(q,b);PORT(q,p);(void)invoke(q);}
static bool wrap_bind(pc_port *p,pc_scope s,pc_scope replacement){p4_request q=req(P4_PORT_BIND);PORT(q,p);q.scope=s;q.replacement=replacement;return invoke(q).value!=0;}
static bool wrap_advance(pc_port *p,int64_t now){p4_request q=req(P4_PORT_ADVANCE);PORT(q,p);q.now=now;return invoke(q).value!=0;}
static pc_cue wrap_estimate(const pc_policy *b,int64_t now){p4_request q=req(P4_ESTIMATE);q.policy=(pc_policy*)b;q.policy_bytes=sizeof *b;q.now=now;return invoke(q).cue;}
static bool wrap_ready(const pc_policy *b,int64_t now){p4_request q=req(P4_REACTION);q.policy=(pc_policy*)b;q.policy_bytes=sizeof *b;q.now=now;return invoke(q).value!=0;}

/* Reuse the exact authored synthetic scenarios; all calls now cross the exported ABI. */
#define pc_port_init wrap_port_init
#define pc_policy_init wrap_policy_init
#define pco_bridge_init wrap_bridge_init
#define pco_target_bind wrap_target_bind
#define pco_step wrap_step
#define pc_policy_receipt wrap_policy_receipt
#define pc_port_receipt wrap_port_receipt
#define pc_policy_end wrap_end
#define pc_port_bind wrap_bind
#define pc_port_advance wrap_advance
#define pc_estimate wrap_estimate
#define pc_reaction_ready wrap_ready
#define arm_probe callable_probe_body
#include "arm_probe.c"
#undef arm_probe

static bool fill_is(const void *p,size_t n,unsigned char byte){const unsigned char *q=p;for(size_t i=0;i<n;i++)if(q[i]!=byte)return false;return true;}
static bool guard_checks(uint32_t *bad){
    unsigned fail=0;
#define VALID(X) do{if(!(X))fail++;}while(0)
    p4_request q=req(P4_LAYOUT);p4_response r;
    VALID(api(&q,&r)==P4_OK);
    const uint32_t expected[P4_LAYOUT_WORDS]={
        sizeof(pc_port),_Alignof(pc_port),sizeof(pc_policy),_Alignof(pc_policy),sizeof(pco_bridge),_Alignof(pco_bridge),
        sizeof(p4_request),_Alignof(p4_request),sizeof(p4_response),_Alignof(p4_response),sizeof(pco_route_view),_Alignof(pco_route_view),
        sizeof(pc_receipt),_Alignof(pc_receipt),sizeof(pc_offer),_Alignof(pc_offer),PCO_WIRE_BYTES,P4_ABI_VERSION};
    for(size_t i=0;i<P4_LAYOUT_WORDS;i++)VALID(r.layout[i]==expected[i]);
    struct {uint32_t before[4];pc_port port;uint32_t after[4];} g;
    memset(&g,0xa5,sizeof g);memset(&g.port,0,sizeof g.port);
    q=req(P4_PORT_INIT);PORT(q,&g.port);q.scope=(pc_scope){1,1,0,1,1};q.port_bytes--;
    memset(&r,0x5a,sizeof r);
    VALID(api(&q,&r)==P4_INVALID);VALID(fill_is(&g.port,sizeof g.port,0));VALID(fill_is(&r,sizeof r,0x5a));
    q.port_bytes++;
    VALID(api(&q,&r)==P4_OK&&r.value==1);VALID(g.port.owner.scene==1&&g.port.phase==PC_EMPTY);
    VALID(fill_is(g.before,sizeof g.before,0xa5)&&fill_is(g.after,sizeof g.after,0xa5));
    VALID(api(&q,&r)==P4_INVALID); // populated port not blindly reset
    q=req(P4_POLICY_INIT);PORT(q,&g.port);q.policy=(pc_policy*)&g.port;q.policy_bytes=sizeof(pc_policy);q.scope=g.port.owner;
    VALID(api(&q,&r)==P4_INVALID); // overlapping caller-owned storage
    q=req(P4_LAYOUT);q.version=0;VALID(api(&q,&r)==P4_INVALID);
    *bad=fail;
#undef VALID
    return fail==0;
}
uint32_t arm_callable_probe(const caller_args *a){
    api=a->entry;unexpected=0;
    uint32_t guard_fail=0;
    bool guards=guard_checks(&guard_fail);
    uint32_t rc=callable_probe_body(a->shown,a->hidden,a->mixed,a->out);
    a->out[120]=guards;a->out[121]=guard_fail;a->out[122]=unexpected;
    a->out[123]=sizeof(p4_request);a->out[124]=sizeof(p4_response);
    return rc+guard_fail+unexpected;
}
