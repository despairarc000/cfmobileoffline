#include "phase4_callable_abi.h"
#include "string.h"
#include <stdint.h>

typedef struct { uintptr_t begin,end; } span;
static bool region(const void *p,size_t n,size_t align,span *s){
    uintptr_t x=(uintptr_t)p;
    if(!x||!n||x%align||n>UINTPTR_MAX-x)return false;
    *s=(span){x,x+n};return true;
}
static bool overlaps(span a,span b){return a.begin<b.end&&b.begin<a.end;}
static bool add(span *list,size_t *n,const void *p,size_t bytes,size_t align){
    span s;if(!region(p,bytes,align,&s))return false;
    for(size_t i=0;i<*n;i++)if(overlaps(s,list[i]))return false;
    list[(*n)++]=s;return true;
}
#define OPTIONAL(P,N,TYPE) do{if((P)!=NULL){if((N)<sizeof(TYPE)||!add(list,&n,(P),sizeof(TYPE),_Alignof(TYPE)))return P4_INVALID;}else if((N)!=0)return P4_INVALID;}while(0)
static bool zeroed(const void *p,size_t n){const unsigned char *b=p;for(size_t i=0;i<n;i++)if(b[i]!=0)return false;return true;}
static bool valid_scope(pc_scope s){return s.scene&&s.round&&s.birth&&s.epoch;}
#define REQUIRE(P) do{if(!(P))return P4_INVALID;}while(0)

__attribute__((visibility("default")))
uint32_t p4_call_v1(const p4_request *q,p4_response *r){
    span list[7];size_t n=0;
    if(!add(list,&n,q,sizeof *q,_Alignof(p4_request))||!add(list,&n,r,sizeof *r,_Alignof(p4_response)))return P4_INVALID;
    if(q->version!=P4_ABI_VERSION||q->size!=sizeof *q||q->operation>P4_REACTION||q->flags>1)return P4_INVALID;
    if(q->flags&&q->operation!=P4_STEP&&q->operation!=P4_STOCK)return P4_INVALID;
    OPTIONAL(q->port,q->port_bytes,pc_port);
    OPTIONAL(q->policy,q->policy_bytes,pc_policy);
    OPTIONAL(q->bridge,q->bridge_bytes,pco_bridge);
    if(q->wire){
        if(q->operation!=P4_STEP||q->wire_bytes!=PCO_WIRE_BYTES||!add(list,&n,q->wire,q->wire_bytes,1))return P4_INVALID;
    }else if(q->wire_bytes)return P4_INVALID;
    if(q->routes){
        if(q->operation!=P4_STEP||q->route_bytes!=sizeof(pco_route_view)||
           !add(list,&n,q->routes,sizeof(pco_route_view),_Alignof(pco_route_view)))return P4_INVALID;
    }else if(q->route_bytes)return P4_INVALID;
    /* All buffer validation precedes writes. Reject absent required buffers. */
    switch(q->operation){
    case P4_LAYOUT:break;
    case P4_PORT_INIT:REQUIRE(q->port&&valid_scope(q->scope)&&zeroed(q->port,sizeof *q->port));break;
    case P4_PORT_ADVANCE:case P4_PORT_BIND:case P4_PORT_RECEIPT:REQUIRE(q->port);break;
    case P4_POLICY_INIT:REQUIRE(q->policy&&q->port&&valid_scope(q->scope)&&zeroed(q->policy,sizeof *q->policy));break;
    case P4_POLICY_RECEIPT:case P4_END:case P4_STOCK:REQUIRE(q->policy&&q->port);break;
    case P4_BRIDGE_INIT:REQUIRE(q->bridge&&q->policy&&q->port&&zeroed(q->bridge,sizeof *q->bridge));break;
    case P4_TARGET_BIND:case P4_TARGET_RETIRE:REQUIRE(q->bridge);break;
    case P4_STEP:REQUIRE(q->policy&&q->port&&q->bridge&&q->wire);break;
    case P4_ESTIMATE:case P4_REACTION:REQUIRE(q->policy);break;
    default:return P4_INVALID;
    }
    memset(r,0,sizeof *r);
    r->version=P4_ABI_VERSION;r->size=sizeof *r;
    switch(q->operation){
    case P4_LAYOUT:{
        const uint32_t a[P4_LAYOUT_WORDS]={
            sizeof(pc_port),_Alignof(pc_port),sizeof(pc_policy),_Alignof(pc_policy),
            sizeof(pco_bridge),_Alignof(pco_bridge),sizeof(p4_request),_Alignof(p4_request),
            sizeof(p4_response),_Alignof(p4_response),sizeof(pco_route_view),_Alignof(pco_route_view),
            sizeof(pc_receipt),_Alignof(pc_receipt),sizeof(pc_offer),_Alignof(pc_offer),
            PCO_WIRE_BYTES,P4_ABI_VERSION
        };
        memcpy(r->layout,a,sizeof a);break;
    }
    case P4_PORT_INIT:pc_port_init(q->port,q->scope);r->value=1;break;
    case P4_PORT_ADVANCE:r->value=pc_port_advance(q->port,q->now);break;
    case P4_PORT_BIND:r->value=pc_port_bind(q->port,q->scope,q->replacement);break;
    case P4_POLICY_INIT:r->value=pc_policy_init(q->policy,q->port,q->scope);break;
    case P4_BRIDGE_INIT:r->value=pco_bridge_init(q->bridge,q->policy,q->port);break;
    case P4_TARGET_BIND:r->value=pco_target_bind(q->bridge,q->target);break;
    case P4_TARGET_RETIRE:r->value=pco_target_retire(q->bridge,q->target);break;
    case P4_STEP:r->step=pco_step(q->bridge,q->policy,q->port,q->wire,q->wire_bytes,q->now,q->routes,q->flags!=0);break;
    case P4_PORT_RECEIPT:r->value=pc_port_receipt(q->port,q->receipt);break;
    case P4_POLICY_RECEIPT:r->value=pc_policy_receipt(q->policy,q->port,q->receipt);break;
    case P4_END:pc_policy_end(q->policy,q->port);r->value=1;break;
    case P4_STOCK:r->value=pc_policy_stock(q->policy,q->port,q->flags!=0);break;
    case P4_ESTIMATE:r->cue=pc_estimate(q->policy,q->now);break;
    case P4_REACTION:r->value=pc_reaction_ready(q->policy,q->now);break;
    default:return P4_INVALID;
    }
    return P4_OK;
}
