/* Test the public API only. The two independent fictional bots never exchange
 * storage or life events in correct routing. No engine, phone or vendor input. */
#include "phase4_callable_abi.h"
#ifndef SCOPE_FREESTANDING
#include <stdio.h>
#include <stdlib.h>
#endif
#include <string.h>

typedef struct { pc_port p; pc_policy b; pco_bridge h; } actor;
static unsigned checks, passed, cases, bad_cases, controls, bad_controls;
static int target_ok;
#ifdef SCOPE_FREESTANDING
static p4_call_fn flow;
#define CALL flow
static void fail_setup(void){__builtin_trap();}
static int bytes_equal(const void *v,const void *w,size_t n){const unsigned char *a=v,*b=w;while(n--)if(*a++!=*b++)return 0;return 1;}
#else
#define CALL p4_call_v1
static void fail_setup(void){fputs("incorrect positive fixture\n",stderr);exit(2);}
static int bytes_equal(const void *a,const void *b,size_t n){return memcmp(a,b,n)==0;}
#endif
static const char *where;
static void ck(int ok){++checks;if(ok){++passed;return;}
#ifndef SCOPE_FREESTANDING
if(target_ok)fprintf(stderr,"failure in %s\n",where);
#endif
target_ok=0;}
static void begin(const char *s,int ctrl){where=s;target_ok=1;if(ctrl)++controls;else ++cases;}
static void finish(int ctrl){if(!target_ok){if(ctrl)++bad_controls;else ++bad_cases;}}
static p4_request req(p4_operation op){p4_request q={.version=P4_ABI_VERSION,.size=sizeof q,.operation=op};return q;}
static p4_response run(const p4_request *q){p4_response r;memset(&r,0,sizeof r);if(CALL(q,&r)!=P4_OK)fail_setup();return r;}
static p4_request pair(p4_operation op,actor *b,actor *p){p4_request q=req(op);q.policy=&b->b;q.policy_bytes=sizeof b->b;q.port=&p->p;q.port_bytes=sizeof p->p;return q;}
static void wr32(uint8_t *p,uint32_t v){for(int i=0;i<4;i++)p[i]=(uint8_t)(v>>(8*i));}
static void wr64(uint8_t *p,uint64_t v){for(int i=0;i<8;i++)p[i]=(uint8_t)(v>>(8*i));}
static pco_step_result step(actor *a,unsigned seq,int64_t now){
    uint8_t w[PCO_WIRE_BYTES]={0};pc_scope s=a->p.owner;wr32(w,PCO_MAGIC);w[4]=PCO_VERSION;w[6]=PCO_WIRE_BYTES;
    wr32(w+8,PCO_UNKNOWN);wr32(w+16,s.scene);wr32(w+20,s.round);wr32(w+24,s.slot);wr32(w+28,s.birth);wr32(w+32,s.epoch);
    wr64(w+40,seq);wr64(w+48,(uint64_t)now);wr64(w+56,UINT64_MAX);wr64(w+64,(uint64_t)now);
    pco_route_view route={.version=1,.owner=s,.revision=seq,.observed_at=now,.complete=true,.count=1,.cues={{17,2}}};
    p4_request q=pair(P4_STEP,a,a);q.bridge=&a->h;q.bridge_bytes=sizeof a->h;q.wire=w;q.wire_bytes=sizeof w;q.routes=&route;q.route_bytes=sizeof route;q.now=now;
    return run(&q).step;
}
static p4_response receipt(actor *b,actor *p,pc_receipt r){p4_request q=pair(P4_POLICY_RECEIPT,b,p);q.receipt=r;return run(&q);}
static void expect(int ok){if(!ok)fail_setup();}
static void init(actor *a,pc_scope s){
    memset(a,0,sizeof *a);
    p4_request q=req(P4_PORT_INIT);q.port=&a->p;q.port_bytes=sizeof a->p;q.scope=s;expect(run(&q).value==1);
    q=pair(P4_POLICY_INIT,a,a);q.scope=s;expect(run(&q).value==1);
    q=pair(P4_BRIDGE_INIT,a,a);q.bridge=&a->h;q.bridge_bytes=sizeof a->h;expect(run(&q).value==1);
}
static void prep(actor *a,pc_scope s,int stage){
    init(a,s); if(!stage)return;
    pco_step_result out=step(a,1,10);expect(out.observation==PCO_NO_UPDATE&&out.offered&&out.offer.goal.kind==PC_ROAM);
    if(stage>=2){pc_receipt r={.kind=PC_ACK,.token=a->p.offer.token,.at=10};expect(receipt(a,a,r).value==PC_ACCEPTED);}
    out=step(a,2,20);expect(!out.offered&&out.observation==PCO_NO_UPDATE);
}
static pc_scope variation(pc_scope s,int k){switch(k){case 0:s.scene++;break;case 1:s.round++;break;case 2:s.slot++;break;case 3:s.birth++;break;case 4:s.epoch++;break;}return s;}
static void cross(pc_scope first,pc_scope second,int k,int stage){
    actor a,b;prep(&a,first,stage);prep(&b,second,stage);expect(a.b.claim==b.b.claim&&a.b.claim==1);
    unsigned char olda[sizeof a],oldb[sizeof b];memcpy(olda,&a,sizeof a);memcpy(oldb,&b,sizeof b);
    p4_request q=pair(k==0?P4_END:k==1?P4_STOCK:P4_POLICY_RECEIPT,&a,&b);
    if(k==1)q.flags=1;
    if(k>=2){q.receipt=(pc_receipt){.kind=(pc_receipt_kind)(k-2),.token=b.p.offer.token,.route=b.p.offer.goal.cue,.at=20,.quiet=true,.along_mm=80};}
    uint32_t v=run(&q).value;
    ck(bytes_equal(olda,&a,sizeof a));ck(bytes_equal(oldb,&b,sizeof b));ck(v==(k<2?0:PC_IGNORED));
}
static void positive(pc_scope s){
    actor a;prep(&a,s,1);
    pc_receipt r={.kind=PC_ACK,.token=a.p.offer.token,.at=20};
    ck(receipt(&a,&a,r).value==PC_ACCEPTED);ck(a.p.phase==PC_RUNNING);
    r.kind=PC_DONE;r.quiet=true;r.route=a.p.offer.goal.cue;
    ck(receipt(&a,&a,r).value==PC_COMPLETED);ck(a.p.phase==PC_EMPTY&&a.b.rotor.id==17);
    p4_request q=pair(P4_STOCK,&a,&a);q.flags=1;ck(run(&q).value==1&&a.p.stock);
}
static void rebinding(pc_scope s,int before_dead,int settle_port,int quiet_first){
    actor old;prep(&old,s,2);
    const pc_token old_token=old.p.offer.token;
    if(before_dead){p4_request end=pair(P4_END,&old,&old);ck(run(&end).value==1&&old.p.dead&&!old.b.live&&old.p.phase==PC_DRAINING);}
    pc_scope n=s;n.epoch++;n.birth+=before_dead;
    p4_request q=req(P4_PORT_BIND);q.port=&old.p;q.port_bytes=sizeof old.p;q.scope=s;q.replacement=n;ck(run(&q).value==1&&old.p.phase==PC_DRAINING);
    pc_policy next={0};q=req(P4_POLICY_INIT);q.policy=&next;q.policy_bytes=sizeof next;q.port=&old.p;q.port_bytes=sizeof old.p;q.scope=n;ck(run(&q).value==1);
    pc_receipt r={.kind=PC_RELEASED,.token=old_token,.at=20,.quiet=!quiet_first};
    q=req(P4_POLICY_RECEIPT);q.policy=&next;q.policy_bytes=sizeof next;q.port=&old.p;q.port_bytes=sizeof old.p;q.receipt=r;
    ck(run(&q).value==PC_IGNORED&&old.p.phase==PC_DRAINING);
    q=settle_port?req(P4_PORT_RECEIPT):pair(P4_POLICY_RECEIPT,&old,&old);
    q.port=&old.p;q.port_bytes=sizeof old.p;q.receipt=r;ck(run(&q).value==PC_OBSOLETE);
    if(quiet_first){ck(old.p.phase==PC_DRAINING);q.receipt.quiet=true;ck(run(&q).value==PC_OBSOLETE);}
    ck(old.p.phase==PC_EMPTY);ck(run(&q).value==PC_IGNORED);ck(next.status==PC_READY&&next.live);
}
static void suite(void){
    const pc_scope s={2,3,4,5,6};
    for(int k=0;k<5;k++)for(int flip=0;flip<2;flip++)for(int op=0;op<7;op++)
        for(int stage=op<2?0:1;stage<=2;stage++){
            const pc_scope t=variation(s,k);begin("misrouted policy/port",0);cross(flip?t:s,flip?s:t,op,stage);finish(0);
        }
    begin("same-owner public operations",1);positive(s);finish(1);
    for(int d=0;d<2;d++)for(int p=0;p<2;p++)for(int q=0;q<2;q++){begin("surviving old lease",1);rebinding(s,d,p,q);finish(1);}
}
#ifdef SCOPE_FREESTANDING
uint32_t scope_entry(p4_call_fn fn,uint32_t out[6]){
    flow=fn;suite();out[0]=cases;out[1]=bad_cases;out[2]=controls;out[3]=bad_controls;out[4]=checks;out[5]=passed;return 0;
}
#else
int main(int argc,char **argv){
    const int old=argc==2&&!strcmp(argv[1],"--baseline");if(argc>2||(argc==2&&!old))return 2;
    suite();
    printf("cross_owner_histories=%u cross_owner_failures=%u control_histories=%u control_failures=%u assertions=%u assertions_passed=%u\n",cases,bad_cases,controls,bad_controls,checks,passed);
    return (cases==160&&controls==9&&checks==553&&!bad_controls&&(old?(bad_cases==140&&passed==193):(!bad_cases&&passed==checks)))?0:1;
}

#endif
