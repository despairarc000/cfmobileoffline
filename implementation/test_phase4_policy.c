#include "phase4_policy.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>

static const pc_scope S={1,1,0,1,1};
static const pc_track T={1,1,1,1};
/* Lexical order from prior Python fixture: amber, blue, green. */
static const pc_cue A={2,1},B={1,1},C={3,1},UP={2,2},NONE={0,0};
static unsigned checks=0;
#define CHECK(x) do { checks++; if(!(x)){fprintf(stderr,"FAIL line %d: %s\n",__LINE__,#x);exit(1);} } while(0)
static bool cue_equal(pc_cue a,pc_cue b){return a.id==b.id&&a.surface==b.surface;}
static bool tok_equal(pc_token a,pc_token b){return a.serial==b.serial&&a.owner.scene==b.owner.scene&&a.owner.round==b.owner.round&&
    a.owner.slot==b.owner.slot&&a.owner.birth==b.owner.birth&&a.owner.epoch==b.owner.epoch;}
static const char *cue_name(pc_cue c){if(c.id==1)return "amber";if(c.id==2)return "blue";if(c.id==3)return "green";return "-";}
static pc_sight sight(int64_t t,pc_sight_kind kind,pc_cue cue){return (pc_sight){.kind=kind,.observer=S,.target=T,.cue=cue,.seq=(uint64_t)t,.at=t};}
static pc_snapshot snapshot(int64_t t,pc_sight ev){
    pc_snapshot s={.now=t,.sight=ev,.route_count=3,.routes={{2,1},{1,1},{3,1}}};
    return s;
}
static pc_receipt receipt(pc_offer o,pc_receipt_kind k,int64_t t,bool quiet){return (pc_receipt){.token=o.token,.kind=k,.at=t,.quiet=quiet};}

typedef struct {
    pc_policy b;pc_port p;pc_cue hidden;
    uint32_t motion;bool empty, sticky;
    int64_t first_empty,reveal,response;
    unsigned completed;
    struct {pc_kind offer,current;pc_cue offered,goal,estimate,truth;uint64_t episodes;bool visible,ready;} row[60];
} world;
static void init_world(world *w,pc_cue hidden){
    memset(w,0,sizeof *w);w->hidden=hidden;w->first_empty=w->reveal=w->response=PC_MS_NONE;
    pc_port_init(&w->p,S);CHECK(pc_policy_init(&w->b,&w->p,S));
}
static void step_world(world *w,int64_t t,pc_sight seen,bool print){
    pc_cue truth=seen.kind==PC_SEEN?seen.cue:(t/200%2==0?w->hidden:cue_equal(w->hidden,C)?B:C);
    pc_snapshot s=snapshot(t,seen);pc_offer out={0};
    bool offered=pc_policy_tick(&w->b,&w->p,&s,&out);
    if(offered){
        w->motion=0;
        CHECK(pc_policy_receipt(&w->b,&w->p,receipt(out,PC_ACK,t,false))==PC_ACCEPTED);
        if(print)printf("offer,%lld,%s,%s\n",(long long)t,pc_kind_name(out.goal.kind),cue_name(out.goal.cue));
        if(w->reveal>=0&&out.goal.kind==PC_RESPOND&&cue_equal(out.goal.cue,w->hidden)&&w->response<0)w->response=t;
    }
    if(w->p.phase!=PC_EMPTY){
        pc_offer o=w->p.offer;
        if(w->p.phase==PC_DRAINING){
            CHECK(pc_policy_receipt(&w->b,&w->p,receipt(o,PC_RELEASED,t,true))==PC_OBSOLETE);
        } else if(w->p.phase==PC_RUNNING){
            pc_goal g=o.goal;
            if((g.kind==PC_INSPECT||g.kind==PC_ROAM)&&!w->sticky){
                w->motion+=100;pc_receipt r=receipt(o,PC_PROGRESS,t,false);r.route=g.cue;r.along_mm=w->motion;
                pc_policy_receipt(&w->b,&w->p,r);
                if(w->motion>=300){
                    bool checked=g.kind==PC_INSPECT&&!cue_equal(truth,g.cue);
                    if(checked&&!w->empty)w->first_empty=t;
                    w->empty|=checked;
                    r=receipt(o,PC_DONE,t,true);r.route=g.cue;r.empty=checked;
                    CHECK(pc_policy_receipt(&w->b,&w->p,r)==PC_COMPLETED);w->completed++;
                }
            } else if(g.kind!=PC_INSPECT&&g.kind!=PC_ROAM&&t-o.at>=300){
                CHECK(pc_policy_receipt(&w->b,&w->p,receipt(o,PC_DONE,t,true))==PC_COMPLETED);w->completed++;
            }
        }
    }
    size_t i=(size_t)(t/100);w->row[i].offer=offered?out.goal.kind:PC_IDLE;
    w->row[i].offered=offered?out.goal.cue:NONE;
    w->row[i].current=w->p.phase==PC_EMPTY?PC_IDLE:w->p.offer.goal.kind;
    w->row[i].goal=w->p.phase==PC_EMPTY?NONE:w->p.offer.goal.cue;
    w->row[i].estimate=pc_estimate(&w->b,t);w->row[i].truth=truth;w->row[i].episodes=w->b.episodes;
    w->row[i].visible=w->b.visible;w->row[i].ready=pc_reaction_ready(&w->b,t);
}
static void run_world(world *w,pc_cue hidden,bool reveal,bool print){
    init_world(w,hidden);
    for(int64_t t=0;t<6000;t+=100){
        pc_sight ev;
        if(t<=400||(800<=t&&t<=1200)||(1600<=t&&t<=2000))ev=sight(t,PC_SEEN,A);
        else if(t<2100)ev=sight(t,PC_MISS,NONE);
        else if(reveal&&w->empty){
            if(w->reveal<0)w->reveal=t;
            ev=t<w->reveal+500?sight(t,PC_SEEN,hidden):sight(t,PC_MISS,NONE);
        }else ev=sight(t,PC_MISS,NONE);
        step_world(w,t,ev,print);
    }
}
static bool same_row(world *a,world *b,size_t i){
    return a->row[i].offer==b->row[i].offer&&a->row[i].current==b->row[i].current&&
      cue_equal(a->row[i].offered,b->row[i].offered)&&cue_equal(a->row[i].goal,b->row[i].goal)&&
      cue_equal(a->row[i].estimate,b->row[i].estimate)&&a->row[i].episodes==b->row[i].episodes&&
      a->row[i].visible==b->row[i].visible&&a->row[i].ready==b->row[i].ready;
}
static void paired_tests(bool print){
    world a,b,c;
    run_world(&a,B,true,print);CHECK(a.b.episodes==4);CHECK(a.first_empty==3000);
    CHECK(a.reveal==3100);CHECK(a.response==3500);CHECK(a.completed==8);
    run_world(&b,B,false,false);run_world(&c,C,false,false);
    unsigned hidden_diff=0,decision_diff=0;
    for(size_t i=0;i<60;i++){
        if(!cue_equal(b.row[i].truth,c.row[i].truth))hidden_diff++;
        if(!same_row(&b,&c,i))decision_diff++;
    }
    CHECK(hidden_diff==45);CHECK(decision_diff==0);
    run_world(&c,C,true,false);
    CHECK(c.reveal==a.reveal);
    for(size_t i=0;i<(size_t)(a.reveal/100);i++)CHECK(same_row(&a,&c,i));
    CHECK(!same_row(&a,&c,(size_t)(a.reveal/100)));
    if(print)printf("summary,%llu,%lld,%lld,%lld,%u,%u,%u\n",(unsigned long long)a.b.episodes,
                    (long long)a.first_empty,(long long)a.reveal,(long long)a.response,a.completed,hidden_diff,decision_diff);
}
static void new_policy(pc_policy *b,pc_port *p){pc_port_init(p,S);CHECK(pc_policy_init(b,p,S));}
static void change_death(void){
    pc_port p;pc_policy b,duplicate,newer;pc_offer old,o;new_policy(&b,&p);
    CHECK(!pc_policy_init(&duplicate,&p,S));
    pc_snapshot s=snapshot(0,sight(0,PC_MISS,NONE));
    CHECK(pc_policy_tick(&b,&p,&s,&old));
    CHECK(pc_policy_receipt(&b,&p,receipt(old,PC_ACK,0,false))==PC_ACCEPTED);
    CHECK(!pc_policy_tick(&duplicate,&p,&s,&o));CHECK(p.phase==PC_RUNNING);
    s.now=100;s.sight=sight(100,PC_MISS,NONE);CHECK(!pc_policy_tick(&b,&p,&s,&o));
    pc_policy_end(&b,&p);CHECK(b.status==PC_DEAD&&p.dead&&p.phase==PC_DRAINING);
    pc_scope other=S;other.slot=2;other.epoch=2;CHECK(!pc_port_bind(&p,S,other));
    other=S;other.epoch=2;CHECK(!pc_port_bind(&p,S,other));
    CHECK(!pc_policy_init(&duplicate,&p,S));CHECK(p.stop_count==1);
    CHECK(pc_port_receipt(&p,receipt(old,PC_RELEASED,300,true))==PC_FUTURE);
    CHECK(p.phase==PC_DRAINING&&p.now==100);
    CHECK(pc_port_advance(&p,300));CHECK(!pc_port_advance(&p,299));
    pc_receipt bogus=receipt(old,PC_RELEASED,300,true);bogus.token.serial++;
    CHECK(pc_port_receipt(&p,bogus)==PC_IGNORED);
    CHECK(pc_port_receipt(&p,receipt(old,PC_DONE,300,false))==PC_OBSOLETE);CHECK(p.phase==PC_DRAINING);
    other=S;other.birth=2;other.epoch=2;CHECK(pc_port_bind(&p,S,other));
    CHECK(pc_policy_init(&newer,&p,other));s.now=300;s.sight.observer=other;s.sight.at=300;s.sight.seq=300;
    CHECK(!pc_policy_tick(&newer,&p,&s,&o));
    CHECK(pc_port_receipt(&p,receipt(old,PC_RELEASED,299,true))==PC_IGNORED);
    CHECK(pc_port_receipt(&p,receipt(old,PC_RELEASED,300,true))==PC_OBSOLETE);
    CHECK(p.phase==PC_EMPTY&&b.status==PC_DEAD&&b.now==100);
    s.now=301;s.sight.at=301;s.sight.seq=301;
    CHECK(pc_policy_tick(&newer,&p,&s,&o));CHECK(!tok_equal(o.token,old.token));
    CHECK(pc_port_receipt(&p,receipt(old,PC_RELEASED,300,true))==PC_IGNORED);CHECK(p.phase==PC_PENDING);
    other=S;other.epoch=3;CHECK(!pc_port_bind(&p,p.owner,other));
}
static void malformed_freshness(void){
    pc_port p;pc_policy b;pc_offer o;new_policy(&b,&p);
    pc_snapshot s=snapshot(0,sight(0,PC_SEEN,A));
    CHECK(pc_policy_tick(&b,&p,&s,&o));pc_policy_receipt(&b,&p,receipt(o,PC_ACK,0,false));
    for(int64_t t=100;t<=1000;t+=100){
        s=snapshot(t,sight(t,PC_SEEN,NONE));pc_policy_tick(&b,&p,&s,&o);
    }
    CHECK(!b.visible);CHECK(!pc_reaction_ready(&b,1000));CHECK(b.last_at==0);CHECK(b.episodes==1);
    s=snapshot(1100,sight(1100,PC_SEEN,A));s.sight.observer.epoch=0;
    pc_policy_tick(&b,&p,&s,&o);CHECK(!b.visible);
}
static void episodes(void){
    pc_policy b;pc_port p;pc_offer o;new_policy(&b,&p);
    for(int64_t t=0;t<2100;t+=100){
        pc_snapshot s=snapshot(t,sight(t,PC_SEEN,A));pc_policy_tick(&b,&p,&s,&o);
        if(p.phase!=PC_EMPTY)pc_policy_receipt(&b,&p,receipt(p.offer,PC_RELEASED,t,true));
    }
    CHECK(b.episodes==1);CHECK(b.encounter==1);
    pc_snapshot s=snapshot(2100,sight(2100,PC_UNCHECKED,NONE));pc_policy_tick(&b,&p,&s,&o);
    s=snapshot(2400,sight(2400,PC_UNCHECKED,NONE));pc_policy_tick(&b,&p,&s,&o);CHECK(!b.visible);
    s=snapshot(2500,sight(2500,PC_SEEN,A));pc_policy_tick(&b,&p,&s,&o);CHECK(b.encounter==1);CHECK(b.episodes==2);
    s=snapshot(2600,sight(2600,PC_MISS,NONE));pc_policy_tick(&b,&p,&s,&o);
    s=snapshot(3000,sight(3000,PC_SEEN,A));pc_policy_tick(&b,&p,&s,&o);CHECK(b.encounter==2);CHECK(!pc_reaction_ready(&b,3000));
    s=snapshot(3100,sight(3100,PC_SEEN,B));s.sight.target.birth=2;pc_policy_tick(&b,&p,&s,&o);CHECK(b.encounter==3);
    s=snapshot(3200,sight(3200,PC_SEEN,A));pc_policy_tick(&b,&p,&s,&o);CHECK(b.track.birth==2&&cue_equal(b.last,B));
}
static void stall_and_receipts(void){
    pc_port p;pc_policy b;pc_offer o;
    new_policy(&b,&p);unsigned offered=0;
    for(int64_t t=0;t<=12000;t+=100){
        pc_snapshot s=snapshot(t,sight(t,PC_MISS,NONE));s.route_count=1;s.routes[0]=A;
        if(pc_policy_tick(&b,&p,&s,&o)){
            CHECK(pc_policy_receipt(&b,&p,receipt(o,PC_ACK,t,false))==PC_ACCEPTED);
            if(o.goal.kind==PC_ROAM)offered++;
            else CHECK(pc_policy_receipt(&b,&p,receipt(o,PC_DONE,t,true))==PC_COMPLETED);
        }
        if(p.phase==PC_DRAINING)CHECK(pc_policy_receipt(&b,&p,receipt(p.offer,PC_RELEASED,t,true))==PC_OBSOLETE);
    }
    CHECK(offered==2);
    new_policy(&b,&p);
    pc_snapshot s=snapshot(0,sight(0,PC_MISS,NONE));s.route_count=1;s.routes[0]=A;
    CHECK(pc_policy_tick(&b,&p,&s,&o));CHECK(pc_policy_receipt(&b,&p,receipt(o,PC_ACK,0,false))==PC_ACCEPTED);
    CHECK(!pc_policy_stock(&b,&p,false));CHECK(p.phase==PC_RUNNING);
    pc_receipt wrong=receipt(o,PC_DONE,0,true);wrong.route=UP;
    CHECK(pc_policy_receipt(&b,&p,wrong)==PC_FAILURE);CHECK(p.phase==PC_EMPTY);
    new_policy(&b,&p);s.route_count=PC_ROUTE_CAP+1;
    CHECK(pc_policy_tick(&b,&p,&s,&o)&&o.goal.kind==PC_OBSERVE);
}
static void lifetime_recovery(void){
    pc_port p;pc_policy b;pc_offer o;new_policy(&b,&p);
    unsigned transient_fail=0,new_response=0;int64_t first_new=-1;
    for(int64_t t=0;t<11000;t+=100){
        const pc_sight_kind k=t<2000||t>=2600?PC_SEEN:PC_MISS;
        pc_sight ev=sight(t,k,A);if(t>=2600)ev.target.birth=2;
        pc_snapshot s=snapshot(t,ev);
        if(pc_policy_tick(&b,&p,&s,&o)){
            pc_policy_receipt(&b,&p,receipt(o,PC_ACK,t,false));
            pc_receipt done=receipt(o,PC_DONE,t,true);done.route=o.goal.cue;
            if(o.goal.kind==PC_RESPOND&&transient_fail<2){
                CHECK(t==(transient_fail==0?300:700));transient_fail++;done.kind=PC_FAILED;
            }else if(o.goal.kind==PC_RESPOND){CHECK(t>=2600);if(first_new<0)first_new=t;new_response++;}
            pc_policy_receipt(&b,&p,done);
        }
    }
    CHECK(transient_fail==2);CHECK(first_new==2900);CHECK(new_response==81);
}
int main(int argc,char **argv){
    if(argc==2&&strcmp(argv[1],"--trace")==0){paired_tests(true);return 0;}
    paired_tests(false);change_death();malformed_freshness();episodes();stall_and_receipts();lifetime_recovery();
    printf("PASS %u checks; sizeof policy=%zu port=%zu snapshot=%zu receipt=%zu\n",checks,sizeof(pc_policy),sizeof(pc_port),sizeof(pc_snapshot),sizeof(pc_receipt));
    return 0;
}
