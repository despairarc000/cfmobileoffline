#include "phase4_policy.h"
#include "phase4_observation_bridge.h"
#include "string.h"

/* Freestanding synthetic harness. Inputs are only authored JS fixture records.
 * Output is a fixed array of u32 words; no stdio, OS, native engine or device access. */
enum { O_MAGIC,O_CHECKS,O_FAIL,O_FIRST,O_N,O_EPISODES,O_EMPTY,O_REVEAL,O_RESPONSE,O_COMPLETED,
       O_HIDDEN_DIFF,O_DECISION_DIFF,O_POS,O_NEG,O_DEATH,O_MIXED,O_LAYOUT,O_EVENT=32, O_WORDS=128 };
const uint32_t arm_fixture_abi_layout[]={
    sizeof(pc_policy),_Alignof(pc_policy),sizeof(pc_port),_Alignof(pc_port),
    sizeof(pc_snapshot),_Alignof(pc_snapshot),sizeof(pc_receipt),_Alignof(pc_receipt),
    sizeof(pco_bridge),_Alignof(pco_bridge),sizeof(pc_offer),_Alignof(pc_offer),
    sizeof(pco_route_view),_Alignof(pco_route_view),sizeof(void*),_Alignof(void*)
};
static const pc_scope S={1,1,0,1,1};
static const pc_track T={1,1,1,1},OTHER={1,1,2,1};
static const pc_cue B={1,1},C={3,1};
static bool ck(uint32_t *o,bool x,unsigned line){
    o[O_CHECKS]++;if(!x){o[O_FAIL]++;if(!o[O_FIRST])o[O_FIRST]=line;}return x;
}
#define CHECK(o,x) ((void)ck((o),(x),__LINE__))
#define NEED(o,x) do{if(!ck((o),(x),__LINE__))return;}while(0)
static bool cue_eq(pc_cue a,pc_cue b){return a.id==b.id&&a.surface==b.surface;}
static pco_route_view route(int64_t now,pc_scope owner){
    return (pco_route_view){.version=PCO_VERSION,.owner=owner,.revision=(uint64_t)now+1,
       .observed_at=now,.complete=true,.count=3,.cues={{2,1},{1,1},{3,1}}};
}
static pc_receipt rec(pc_offer o,pc_receipt_kind kind,int64_t at,bool quiet){
    return (pc_receipt){.token=o.token,.kind=kind,.at=at,.quiet=quiet};
}
typedef struct {uint32_t field[11];} trace_row;
typedef struct {int32_t empty,reveal,response;uint32_t completed,pos,neg,episodes;} summary;
static bool setup(pc_policy *b,pc_port *p,pco_bridge *a){
    pc_port_init(p,S);
    return pc_policy_init(b,p,S)&&pco_bridge_init(a,b,p)&&pco_target_bind(a,T)&&pco_target_bind(a,OTHER);
}
static void run_world(uint32_t *o,const uint8_t *stream,pc_cue hidden,bool capture,trace_row *rows,summary *sum){
    pc_policy b;pc_port p;pco_bridge a;
    memset(sum,0,sizeof *sum);sum->empty=sum->reveal=sum->response=-1;uint32_t motion=0;
    NEED(o,setup(&b,&p,&a));
    for(uint32_t i=0;i<60;i++){
        int64_t t=(int64_t)i*100;pco_route_view r=route(t,S);
        pco_step_result s=pco_step(&a,&b,&p,stream+i*PCO_WIRE_BYTES,PCO_WIRE_BYTES,t,&r,false);
        NEED(o,s.observation==PCO_POS_UPDATE||s.observation==PCO_NEG_UPDATE);CHECK(o,s.routes_valid);
        if(s.observation==PCO_POS_UPDATE){sum->pos++;if(t>=3100&&sum->reveal<0)sum->reveal=(int32_t)t;}else sum->neg++;
        pc_cue truth=s.observation==PCO_POS_UPDATE?b.last:((t/200)%2==0?hidden:cue_eq(hidden,C)?B:C);
        if(s.offered){
            motion=0;CHECK(o,pc_policy_receipt(&b,&p,rec(s.offer,PC_ACK,t,false))==PC_ACCEPTED);
            if(capture){
                uint32_t n=o[O_N];NEED(o,n<(O_WORDS-O_EVENT)/3);
                uint32_t *e=o+O_EVENT+3*n;e[0]=(uint32_t)t;e[1]=(uint32_t)s.offer.goal.kind;e[2]=s.offer.goal.cue.id;o[O_N]=n+1;
            }
            if(sum->reveal>=0&&s.offer.goal.kind==PC_RESPOND&&cue_eq(s.offer.goal.cue,hidden)&&sum->response<0)sum->response=(int32_t)t;
        }
        if(p.phase==PC_DRAINING){
            CHECK(o,pc_policy_receipt(&b,&p,rec(p.offer,PC_RELEASED,t,true))==PC_OBSOLETE);
        }else if(p.phase==PC_RUNNING){
            pc_offer active=p.offer;pc_goal g=active.goal;
            if(g.kind==PC_ROAM||g.kind==PC_INSPECT){
                pc_receipt progress=rec(active,PC_PROGRESS,t,false);motion+=100;progress.route=g.cue;progress.along_mm=motion;
                (void)pc_policy_receipt(&b,&p,progress);
                if(motion>=300){
                    bool empty=g.kind==PC_INSPECT&&!cue_eq(truth,g.cue);
                    if(empty&&sum->empty<0)sum->empty=(int32_t)t;
                    pc_receipt done=rec(active,PC_DONE,t,true);done.route=g.cue;done.empty=empty;
                    CHECK(o,pc_policy_receipt(&b,&p,done)==PC_COMPLETED);sum->completed++;
                }
            }else if(t-active.at>=300){
                CHECK(o,pc_policy_receipt(&b,&p,rec(active,PC_DONE,t,true))==PC_COMPLETED);sum->completed++;
            }
        }
        pc_cue estimate=pc_estimate(&b,t);
        uint32_t *f=rows[i].field;
        f[0]=s.offered?(uint32_t)s.offer.goal.kind:0;f[1]=s.offered?s.offer.goal.cue.id:0;
        f[2]=p.phase==PC_EMPTY?0:(uint32_t)p.offer.goal.kind;f[3]=p.phase==PC_EMPTY?0:p.offer.goal.cue.id;
        f[4]=estimate.id;f[5]=estimate.surface;f[6]=(uint32_t)b.episodes;f[7]=b.visible;
        f[8]=pc_reaction_ready(&b,t);f[9]=truth.id;f[10]=truth.surface;
    }
    sum->episodes=(uint32_t)b.episodes;
}
static void w32(uint8_t *w,uint32_t v){for(unsigned i=0;i<4;i++)w[i]=(uint8_t)(v>>(i*8));}
static void w64(uint8_t *w,uint64_t v){w32(w,(uint32_t)v);w32(w+4,(uint32_t)(v>>32));}
static void death_and_invalid(uint32_t *o,const uint8_t *shown,const uint8_t *mixed){
    pc_policy b;pc_port p;pco_bridge a;NEED(o,setup(&b,&p,&a));
    pco_route_view rv=route(0,S);
    pco_step_result r=pco_step(&a,&b,&p,shown,PCO_WIRE_BYTES,0,&rv,false);
    NEED(o,r.observation==PCO_POS_UPDATE&&r.offered);
    pc_offer old=r.offer;NEED(o,pc_policy_receipt(&b,&p,rec(old,PC_ACK,0,false))==PC_ACCEPTED);
    pc_policy_end(&b,&p);CHECK(o,p.dead&&p.phase==PC_DRAINING&&b.status==PC_DEAD);
    pc_scope other=S;other.slot=2;other.epoch=2;CHECK(o,!pc_port_bind(&p,S,other));
    other=S;other.epoch=2;CHECK(o,!pc_port_bind(&p,S,other));
    r=pco_step(&a,&b,&p,shown+PCO_WIRE_BYTES,PCO_WIRE_BYTES,100,NULL,false);CHECK(o,r.observation==PCO_BAD);
    CHECK(o,pc_port_receipt(&p,rec(old,PC_RELEASED,300,true))==PC_FUTURE);
    NEED(o,pc_port_advance(&p,300));CHECK(o,!pc_port_advance(&p,299));
    CHECK(o,pc_port_receipt(&p,rec(old,PC_DONE,300,false))==PC_OBSOLETE&&p.phase==PC_DRAINING);
    pc_scope replacement=S;replacement.birth=2;replacement.epoch=2;
    NEED(o,pc_port_bind(&p,S,replacement));
    pc_policy newer;pco_bridge next;NEED(o,pc_policy_init(&newer,&p,replacement));
    NEED(o,pco_bridge_init(&next,&newer,&p));NEED(o,pco_target_bind(&next,T));
    uint8_t w[PCO_WIRE_BYTES];memcpy(w,shown,sizeof w);
    w32(w+28,2);w32(w+32,2);w64(w+48,300);w64(w+56,300);w64(w+64,300);
    r=pco_step(&next,&newer,&p,w,sizeof w,300,NULL,false);
    CHECK(o,r.observation==PCO_POS_UPDATE&&!r.offered);CHECK(o,p.phase==PC_DRAINING);
    CHECK(o,pc_port_receipt(&p,rec(old,PC_RELEASED,299,true))==PC_IGNORED);
    NEED(o,pc_port_receipt(&p,rec(old,PC_RELEASED,300,true))==PC_OBSOLETE);
    r=pco_step(&next,&newer,&p,shown,PCO_WIRE_BYTES,300,NULL,false);CHECK(o,r.observation==PCO_BAD);
    w64(w+40,2);w64(w+48,301);w64(w+56,301);w64(w+64,301);
    r=pco_step(&next,&newer,&p,w,sizeof w,301,NULL,false);NEED(o,r.observation==PCO_POS_UPDATE&&r.offered);
    CHECK(o,pc_port_receipt(&p,rec(old,PC_RELEASED,300,true))==PC_IGNORED&&p.phase==PC_PENDING);
    CHECK(o,b.status==PC_DEAD&&b.now==0);
    o[O_DEATH]=1;

    NEED(o,setup(&b,&p,&a));
    static const pco_result expected[8]={PCO_POS_UPDATE,PCO_NO_UPDATE,PCO_NO_UPDATE,PCO_NO_UPDATE,PCO_NO_UPDATE,PCO_POS_UPDATE,PCO_NO_UPDATE,PCO_NEG_UPDATE};
    for(uint32_t i=0;i<8;i++){
        int64_t t=(int64_t)i*100;rv=route(t,S);r=pco_step(&a,&b,&p,mixed+i*PCO_WIRE_BYTES,PCO_WIRE_BYTES,t,&rv,false);
        NEED(o,r.observation==expected[i]);
        if(p.phase==PC_PENDING)CHECK(o,pc_policy_receipt(&b,&p,rec(p.offer,PC_ACK,t,false))==PC_ACCEPTED);
        else if(p.phase==PC_DRAINING)CHECK(o,pc_policy_receipt(&b,&p,rec(p.offer,PC_RELEASED,t,true))==PC_OBSOLETE);
    }
    CHECK(o,a.last_seq==8&&a.last_origin==700&&b.episodes==2&&b.miss_at==700&&!b.visible);
    CHECK(o,pco_step(&a,&b,&p,mixed+7*PCO_WIRE_BYTES,PCO_WIRE_BYTES,700,NULL,false).observation==PCO_DUPLICATE_OR_LATE);
    NEED(o,setup(&b,&p,&a));
    memcpy(w,shown,sizeof w);w32(w+12,0);CHECK(o,pco_step(&a,&b,&p,w,sizeof w,0,NULL,false).observation==PCO_BAD);
    memcpy(w,shown,sizeof w);w32(w+96,UINT32_C(0x7fc00000));CHECK(o,pco_step(&a,&b,&p,w,sizeof w,0,NULL,false).observation==PCO_BAD);
    CHECK(o,!a.have_scan&&!b.visible&&p.phase==PC_EMPTY);
    o[O_MIXED]=1;
}
/* Serialized synthetic ABI: r0 shown, r1 hidden, r2 mixed, r3 output words. */
uint32_t arm_probe(const uint8_t *shown,const uint8_t *hidden,const uint8_t *mixed,uint32_t *o){
    memset(o,0,O_WORDS*sizeof *o);o[O_MAGIC]=UINT32_C(0x41524d31);
    memcpy(o+O_LAYOUT,arm_fixture_abi_layout,sizeof arm_fixture_abi_layout);
    trace_row x[60],y[60];summary a,c;
    run_world(o,shown,B,true,x,&a);
    o[O_EPISODES]=a.episodes;o[O_EMPTY]=(uint32_t)a.empty;o[O_REVEAL]=(uint32_t)a.reveal;
    o[O_RESPONSE]=(uint32_t)a.response;o[O_COMPLETED]=a.completed;o[O_POS]=a.pos;o[O_NEG]=a.neg;
    run_world(o,hidden,B,false,x,&a);run_world(o,hidden,C,false,y,&c);
    for(size_t i=0;i<60;i++){
        if(x[i].field[9]!=y[i].field[9]||x[i].field[10]!=y[i].field[10])o[O_HIDDEN_DIFF]++;
        for(size_t j=0;j<9;j++)if(x[i].field[j]!=y[i].field[j]){o[O_DECISION_DIFF]++;break;}
    }
    CHECK(o,o[O_N]==21&&o[O_EPISODES]==4&&o[O_EMPTY]==3000&&o[O_REVEAL]==3100&&o[O_RESPONSE]==3500&&o[O_COMPLETED]==8);
    CHECK(o,o[O_POS]==20&&o[O_NEG]==40&&o[O_HIDDEN_DIFF]==45&&o[O_DECISION_DIFF]==0);
    death_and_invalid(o,shown,mixed);
    return o[O_FAIL];
}
