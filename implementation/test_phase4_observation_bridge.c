/* Reuse the exact authored virtual world and assertions, not a second policy model. */
#define main original_policy_fixture_main
#include "test_phase4_policy.c"
#undef main
#include "phase4_observation_bridge.h"

typedef uint8_t wire[PCO_WIRE_BYTES];
static void write32(uint8_t *p,uint32_t v){for(unsigned i=0;i<4;i++)p[i]=(uint8_t)(v>>(8*i));}
static void write64(uint8_t *p,uint64_t v){for(unsigned i=0;i<8;i++)p[i]=(uint8_t)(v>>(8*i));}
static size_t input(const char *path,wire *out,size_t cap){
    FILE *f=fopen(path,"rb");CHECK(f!=NULL);size_t n=0;
    while(n<cap){
        size_t bytes=fread(out[n],1,sizeof(wire),f);
        if(!bytes)break;
        CHECK(bytes==sizeof(wire));n++;
    }
    CHECK(fgetc(f)==EOF);CHECK(!ferror(f));fclose(f);return n;
}
static pco_route_view route(int64_t now,pc_scope owner){
    return (pco_route_view){.version=PCO_VERSION,.owner=owner,.revision=(uint64_t)now+1,
        .observed_at=now,.complete=true,.count=3,.cues={{2,1},{1,1},{3,1}}};
}
static void fresh_bridge(pco_bridge *a,pc_policy *b,pc_port *p){
    new_policy(b,p);CHECK(pco_bridge_init(a,b,p));CHECK(pco_target_bind(a,T));
    const pc_track other={1,1,2,1};CHECK(pco_target_bind(a,other));
}
static pco_step_result ingest(pco_bridge *a,pc_policy *b,pc_port *p,const wire w,int64_t t,const pco_route_view *r){
    return pco_step(a,b,p,w,PCO_WIRE_BYTES,t,r,false);
}
static void run_bridged_world(world *w,wire *in,pc_cue hidden,bool print,unsigned *pos,unsigned *neg){
    init_world(w,hidden);
    pco_bridge a;CHECK(pco_bridge_init(&a,&w->b,&w->p));CHECK(pco_target_bind(&a,T));
    *pos=*neg=0;
    for(size_t i=0;i<60;i++){
        int64_t t=(int64_t)i*100;pco_route_view rv=route(t,S);
        pco_step_result s=ingest(&a,&w->b,&w->p,in[i],t,&rv);
        CHECK(s.observation==PCO_POS_UPDATE||s.observation==PCO_NEG_UPDATE);
        CHECK(s.routes_valid);
        if(s.observation==PCO_POS_UPDATE){(*pos)++;if(t>=3100&&w->reveal<0)w->reveal=t;}
        else (*neg)++;
        const pc_cue truth=s.observation==PCO_POS_UPDATE?w->b.last:(t/200%2==0?w->hidden:cue_equal(w->hidden,C)?B:C);
        pc_offer out=s.offer;
        if(s.offered){
            w->motion=0;CHECK(pc_policy_receipt(&w->b,&w->p,receipt(out,PC_ACK,t,false))==PC_ACCEPTED);
            if(print)printf("offer,%lld,%s,%s\n",(long long)t,pc_kind_name(out.goal.kind),cue_name(out.goal.cue));
            if(w->reveal>=0&&out.goal.kind==PC_RESPOND&&cue_equal(out.goal.cue,w->hidden)&&w->response<0)w->response=t;
        }
        if(w->p.phase!=PC_EMPTY){
            pc_offer o=w->p.offer;
            if(w->p.phase==PC_DRAINING){
                CHECK(pc_policy_receipt(&w->b,&w->p,receipt(o,PC_RELEASED,t,true))==PC_OBSOLETE);
            }else if(w->p.phase==PC_RUNNING){
                pc_goal g=o.goal;
                if(g.kind==PC_INSPECT||g.kind==PC_ROAM){
                    w->motion+=100;pc_receipt r=receipt(o,PC_PROGRESS,t,false);r.route=g.cue;r.along_mm=w->motion;
                    pc_policy_receipt(&w->b,&w->p,r);
                    if(w->motion>=300){
                        bool checked=g.kind==PC_INSPECT&&!cue_equal(truth,g.cue);
                        if(checked&&!w->empty)w->first_empty=t;
                        w->empty|=checked;
                        r=receipt(o,PC_DONE,t,true);r.route=g.cue;r.empty=checked;
                        CHECK(pc_policy_receipt(&w->b,&w->p,r)==PC_COMPLETED);w->completed++;
                    }
                }else if(t-o.at>=300){
                    CHECK(pc_policy_receipt(&w->b,&w->p,receipt(o,PC_DONE,t,true))==PC_COMPLETED);w->completed++;
                }
            }
        }
        w->row[i].offer=s.offered?out.goal.kind:PC_IDLE;
        w->row[i].offered=s.offered?out.goal.cue:NONE;
        w->row[i].current=w->p.phase==PC_EMPTY?PC_IDLE:w->p.offer.goal.kind;
        w->row[i].goal=w->p.phase==PC_EMPTY?NONE:w->p.offer.goal.cue;
        w->row[i].estimate=pc_estimate(&w->b,t);w->row[i].truth=truth;w->row[i].episodes=w->b.episodes;
        w->row[i].visible=w->b.visible;w->row[i].ready=pc_reaction_ready(&w->b,t);
    }
}
static void compare_stream(wire *shown,wire *hidden,bool print){
    world a,b,c;unsigned pos,neg;
    run_bridged_world(&a,shown,B,print,&pos,&neg);
    CHECK(pos==20);CHECK(neg==40);CHECK(a.b.episodes==4);CHECK(a.first_empty==3000);
    CHECK(a.reveal==3100);CHECK(a.response==3500);CHECK(a.completed==8);
    run_bridged_world(&b,hidden,B,false,&pos,&neg);CHECK(pos==15);CHECK(neg==45);
    run_bridged_world(&c,hidden,C,false,&pos,&neg);
    unsigned hidden_diff=0,decision_diff=0;
    for(size_t i=0;i<60;i++){
        if(!cue_equal(b.row[i].truth,c.row[i].truth))hidden_diff++;
        if(!same_row(&b,&c,i))decision_diff++;
    }
    CHECK(hidden_diff==45);CHECK(decision_diff==0);
    if(print)printf("summary,%llu,%lld,%lld,%lld,%u,%u,%u\n",(unsigned long long)a.b.episodes,
                    (long long)a.first_empty,(long long)a.reveal,(long long)a.response,a.completed,hidden_diff,decision_diff);
}
static void mixed(wire *w){
    pco_bridge a;pc_policy b;pc_port p;fresh_bridge(&a,&b,&p);
    const pco_result results[]={PCO_POS_UPDATE,PCO_NO_UPDATE,PCO_NO_UPDATE,PCO_NO_UPDATE,
      PCO_NO_UPDATE,PCO_POS_UPDATE,PCO_NO_UPDATE,PCO_NEG_UPDATE};
    for(size_t i=0;i<8;i++){
        int64_t t=(int64_t)i*100;pco_route_view r=route(t,S);pco_step_result s=ingest(&a,&b,&p,w[i],t,&r);
        CHECK(s.observation==results[i]);CHECK(s.routes_valid);
        if(i==0)CHECK(b.visible&&b.observed_at==0);
        if(i==1||i==2)CHECK(b.visible&&b.observed_at==0);
        if(i==3||i==4)CHECK(!b.visible&&b.observed_at==0&&b.miss_at<0);
        if(i==5||i==6)CHECK(b.visible&&b.observed_at==500);
        if(i==7)CHECK(!b.visible&&b.miss_at==700);
        if(p.phase==PC_PENDING)CHECK(pc_policy_receipt(&b,&p,receipt(p.offer,PC_ACK,t,false))==PC_ACCEPTED);
        else if(p.phase==PC_DRAINING)CHECK(pc_policy_receipt(&b,&p,receipt(p.offer,PC_RELEASED,t,true))==PC_OBSOLETE);
    }
    CHECK(a.last_seq==8);CHECK(a.last_origin==700);CHECK(b.episodes==2);
}
static void malformed(wire *in){
    /* Cold valid bridge each mutation ensures rejection isn't just consequence of earlier damage. */
    wire w;
    const size_t offsets[]={0,4,6,8,12,16,20,24,28,32,36,40,48,56,64,72,76,80,84,88,92,96,108};
    for(size_t i=0;i<sizeof offsets/sizeof offsets[0];i++){
        pco_bridge a;pc_policy b;pc_port p;fresh_bridge(&a,&b,&p);
        memcpy(w,in[0],sizeof w);
        size_t k=offsets[i];
        if(k==40)write64(w+k,0);
        else if(k==48||k==56||k==64)write64(w+k,999);
        else if(k==84||k==88||k==92)write32(w+k,0);
        else if(k==80)write32(w+k,0);
        else if(k==96)write32(w+k,UINT32_C(0x7fc00000)); // out-of-range integer, no float decoding
        else if(k==8)write32(w+k,99);
        else if(k==4||k==6)w[k]^=1;
        else write32(w+k,UINT32_MAX);
        pco_step_result s=ingest(&a,&b,&p,w,0,NULL);
        CHECK(s.observation==PCO_BAD);CHECK(!s.offered&&!a.have_scan&&!b.visible&&p.phase==PC_EMPTY);
    }
    pco_bridge a;pc_policy b;pc_port p;fresh_bridge(&a,&b,&p);
    CHECK(pco_step(&a,&b,&p,in[0],PCO_WIRE_BYTES-1,0,NULL,false).observation==PCO_BAD);
    CHECK(!a.have_scan);
    CHECK(ingest(&a,&b,&p,in[0],0,NULL).observation==PCO_POS_UPDATE);
    CHECK(ingest(&a,&b,&p,in[0],0,NULL).observation==PCO_DUPLICATE_OR_LATE);
    CHECK(a.last_seq==1&&b.observed_at==0);
    memcpy(w,in[1],sizeof w);write32(w+96,1); // coordinates in empty record prohibited
    CHECK(ingest(&a,&b,&p,w,100,NULL).observation==PCO_BAD);
    memcpy(w,in[7],sizeof w);write32(w+96,1); // negative coordinate payload forbidden
    CHECK(ingest(&a,&b,&p,w,700,NULL).observation==PCO_BAD);
    CHECK(a.last_seq==1&&b.observed_at==0);
    memcpy(w,in[7],sizeof w);write32(w+80,2); // exact live other target, but not tracked by policy
    CHECK(ingest(&a,&b,&p,w,700,NULL).observation==PCO_NO_UPDATE);
    CHECK(b.miss_at<0);
}
static void origin_and_life(wire *in){
    pco_bridge a;pc_policy b;pc_port p;fresh_bridge(&a,&b,&p);
    wire w;memcpy(w,in[0],sizeof w);write64(w+64,400); // delivery delayed; origin at 0
    pco_step_result s=ingest(&a,&b,&p,w,400,NULL);
    CHECK(s.observation==PCO_NO_UPDATE&&!b.visible);CHECK(a.last_origin==0);
    CHECK(!pco_target_bind(&a,T));CHECK(pco_target_retire(&a,T));CHECK(!pco_target_bind(&a,T));
    pc_track newer=T;newer.birth=2;CHECK(pco_target_bind(&a,newer));CHECK(!pco_target_retire(&a,T));
    memcpy(w,in[5],sizeof w);
    CHECK(ingest(&a,&b,&p,w,500,NULL).observation==PCO_NO_UPDATE);CHECK(!b.visible);
    write64(w+40,7);write64(w+48,600);write64(w+56,600);write64(w+64,600);write32(w+84,2);
    CHECK(ingest(&a,&b,&p,w,600,NULL).observation==PCO_POS_UPDATE);CHECK(b.visible&&b.track.birth==2);
    CHECK(pco_target_retire(&a,newer));
    memcpy(w,in[1],sizeof w);write64(w+40,8);write64(w+48,700);write64(w+64,700);
    CHECK(ingest(&a,&b,&p,w,700,NULL).observation==PCO_NO_UPDATE);CHECK(!b.visible&&!b.have_last&&b.miss_at<0);
    CHECK(!pco_target_bind(&a,newer));
    // Registry cap retains tombstones; retirement is not permission to reuse an older generation.
    for(uint32_t i=3;i<=PC_TRACK_CAP;i++){pc_track next={1,1,i,1};CHECK(pco_target_bind(&a,next));}
    pc_track overflow={1,1,PC_TRACK_CAP+1,1};CHECK(!pco_target_bind(&a,overflow));
}
static void route_and_death(wire *in){
    pco_bridge a;pc_policy b;pc_port p;fresh_bridge(&a,&b,&p);
    pco_route_view r=route(0,S);
    pco_step_result first=ingest(&a,&b,&p,in[0],0,&r);CHECK(first.routes_valid&&first.offered);
    CHECK(pc_policy_receipt(&b,&p,receipt(first.offer,PC_ACK,0,false))==PC_ACCEPTED);
    r.cues[0]=UP; // immutable same revision changed
    pco_step_result second=ingest(&a,&b,&p,in[1],100,&r);
    CHECK(second.observation==PCO_NO_UPDATE&&!second.routes_valid);CHECK(b.observed_at==0);
    r=route(200,S);r.count=PC_ROUTE_CAP+1;
    CHECK(!ingest(&a,&b,&p,in[2],200,&r).routes_valid);
    r=route(300,S);r.owner.birth=2;
    CHECK(!ingest(&a,&b,&p,in[3],300,&r).routes_valid);
    r=route(400,S);r.cues[1]=r.cues[0];
    CHECK(!ingest(&a,&b,&p,in[4],400,&r).routes_valid);
    // The previous positive owner must not survive death or let an old wire grant a new life.
    pc_policy_end(&b,&p);CHECK(b.status==PC_DEAD&&p.dead);
    CHECK(ingest(&a,&b,&p,in[5],500,NULL).observation==PCO_BAD);
    CHECK(pc_port_receipt(&p,receipt(first.offer,PC_RELEASED,500,true))==PC_FUTURE);
    CHECK(pc_port_advance(&p,500));
    CHECK(pc_port_receipt(&p,receipt(first.offer,PC_RELEASED,500,true))==PC_OBSOLETE);
    pc_scope next=S;next.birth=2;next.epoch=2;
    CHECK(pc_port_bind(&p,S,next));pc_policy newer;CHECK(pc_policy_init(&newer,&p,next));
    pco_bridge nb;CHECK(pco_bridge_init(&nb,&newer,&p));CHECK(pco_target_bind(&nb,T));
    CHECK(ingest(&nb,&newer,&p,in[5],500,NULL).observation==PCO_BAD);
    wire w;memcpy(w,in[5],sizeof w);write32(w+28,2);write32(w+32,2);
    pco_step_result ns=ingest(&nb,&newer,&p,w,500,NULL);CHECK(ns.observation==PCO_POS_UPDATE&&ns.offered);
    CHECK(pc_port_receipt(&p,receipt(first.offer,PC_RELEASED,500,true))==PC_IGNORED);
    CHECK(p.phase==PC_PENDING);
}
int main(int argc,char **argv){
    bool trace=argc==5&&strcmp(argv[1],"--trace")==0;
    if(argc!=5||(strcmp(argv[1],"--trace")&&strcmp(argv[1],"--tests"))){
        fprintf(stderr,"usage: bridge_fixture --tests|--trace shown.bin hidden.bin mixed.bin\n");return 2;
    }
    wire shown[60],hidden[60],mix[8];
    CHECK(input(argv[2],shown,60)==60);CHECK(input(argv[3],hidden,60)==60);CHECK(input(argv[4],mix,8)==8);
    compare_stream(shown,hidden,trace);
    if(trace)return 0;
    mixed(mix);malformed(mix);origin_and_life(mix);route_and_death(mix);
    printf("PASS %u bridge checks; wire=%u bridge=%zu bytes x86 host ABI\n",checks,PCO_WIRE_BYTES,sizeof(pco_bridge));
    return 0;
}
