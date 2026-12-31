#include "phase4_policy.h"
#include <limits.h>
#include <string.h>

/* Host-fixture constants; not native game timing or tuning claims. */
enum { FRESH=250, TRACE_TTL=4500, REACTION=220, MIN_HOLD=300,
       MARGIN=10, PERSIST=120, STALL=1800, ACK_BY=450, DEADLINE=4000,
       MOVE_LIMIT=16000, COOLDOWN=400 };
static const pc_cue NO_CUE={0,0};
static bool slot_eq(pc_scope a,pc_scope b){return a.scene==b.scene&&a.round==b.round&&a.slot==b.slot;}
static bool scope_eq(pc_scope a,pc_scope b){return slot_eq(a,b)&&a.birth==b.birth&&a.epoch==b.epoch;}
static bool track_eq(pc_track a,pc_track b){return a.scene==b.scene&&a.round==b.round&&a.slot==b.slot&&a.birth==b.birth;}
static bool cue_eq(pc_cue a,pc_cue b){return a.id==b.id&&a.surface==b.surface;}
static bool cue_valid(pc_cue a){return a.id!=0&&a.surface!=0;}
static int cue_cmp(pc_cue a,pc_cue b){
    if(a.id!=b.id)return a.id<b.id?-1:1;
    if(a.surface!=b.surface)return a.surface<b.surface?-1:1;
    return 0;
}
static bool goal_eq(pc_goal a,pc_goal b){return a.kind==b.kind&&cue_eq(a.cue,b.cue);}
static bool token_eq(pc_token a,pc_token b){return scope_eq(a.owner,b.owner)&&a.serial==b.serial&&a.serial!=0;}
static bool recent(int64_t t,int64_t a,int64_t age){return a>=0&&t>=a&&t-a<=age;}
static bool elapsed(int64_t t,int64_t a,int64_t age){return a>=0&&t>=a&&t-a>=age;}
static int64_t future(int64_t t,int64_t delta){return t>INT64_MAX-delta?INT64_MAX:t+delta;}
static bool moving(pc_goal g){return g.kind==PC_ROAM||g.kind==PC_INSPECT;}
static bool timed_out(const pc_port *p,int64_t now){
    if(p->phase==PC_PENDING)return elapsed(now,p->offer.at,ACK_BY);
    if(p->phase==PC_RUNNING&&moving(p->offer.goal)){
        /* Only route-matched cumulative progress earns longer travel time.
         * Repeated grants and ACKs never refresh either clock. */
        if(elapsed(now,p->progress_at,STALL))return true;
        if(p->best_mm)return elapsed(now,p->offer.at,MOVE_LIMIT);
    }
    return elapsed(now,p->offer.at,DEADLINE);
}
static bool local_response(pc_goal g){return g.kind==PC_NOTICE||g.kind==PC_RESPOND;}
const char *pc_kind_name(pc_kind k){
    switch(k){
    case PC_NOTICE:return "notice";case PC_RESPOND:return "respond";case PC_WATCH:return "watch";
    case PC_INSPECT:return "inspect";case PC_ROAM:return "roam";case PC_RECOVER:return "recover";
    case PC_OBSERVE:return "observe";default:return "idle";
    }
}

void pc_port_init(pc_port *p,pc_scope owner){memset(p,0,sizeof *p);p->owner=owner;p->receipt_at=PC_MS_NONE;}
bool pc_port_advance(pc_port *p,int64_t now){if(now<p->now||now<0)return false;p->now=now;return true;}
static bool authoritative(const pc_port *p,uint64_t claim){return claim&&claim==p->claim&&!p->dead&&!p->stock;}
/* Claim and offer counters are port-local. Different actors normally have equal
 * counters; equality is useful only within the full actor scope. Lease settlement
 * instead uses the offered scope so a previous life can finish draining. */
static bool current_owner(const pc_policy *b,const pc_port *p){
    return scope_eq(b->scope,p->owner)&&authoritative(p,b->claim);
}
static bool drain(pc_port *p){
    if(p->phase==PC_EMPTY||p->phase==PC_DRAINING)return false;
    p->phase=PC_DRAINING;
    if(p->stop_count<UINT32_MAX)p->stop_count++;
    return true;
}
bool pc_port_bind(pc_port *p,pc_scope old,pc_scope new_owner){
    if(!scope_eq(old,p->owner)||!slot_eq(old,new_owner)||new_owner.epoch<=old.epoch||
       new_owner.birth<old.birth||(p->dead&&new_owner.birth==old.birth)||p->stock)return false;
    p->owner=new_owner;p->claim=0;p->dead=false;drain(p);return true;
}
static bool offer(pc_policy *b,pc_port *p,pc_goal g,int64_t evidence,pc_offer *out){
    if(p->phase!=PC_EMPTY||!current_owner(b,p)||p->next_serial==UINT64_MAX)return false;
    p->offer=(pc_offer){.token={p->owner,++p->next_serial},.goal=g,.at=b->now,
                       .evidence_at=evidence,.encounter=local_response(g)?b->response_revision:0};
    p->lease_claim=b->claim;p->phase=PC_PENDING;p->progress_at=b->now;p->receipt_at=PC_MS_NONE;p->best_mm=0;
    *out=p->offer;return true;
}
pc_result pc_port_receipt(pc_port *p,pc_receipt r){
    if(p->phase==PC_EMPTY||!token_eq(r.token,p->offer.token)||r.at<p->offer.at||r.at<p->receipt_at)return PC_IGNORED;
    if(r.at>p->now)return PC_FUTURE;
    bool running=p->phase==PC_RUNNING&&scope_eq(p->owner,r.token.owner)&&!p->dead;
    if(r.kind==PC_ACK&&p->phase==PC_PENDING&&scope_eq(p->owner,r.token.owner)&&!p->dead){
        p->phase=PC_RUNNING;p->progress_at=r.at;p->receipt_at=r.at;return PC_ACCEPTED;
    }
    if(r.kind==PC_PROGRESS&&running){
        if(!moving(p->offer.goal)||!cue_eq(r.route,p->offer.goal.cue)||r.at<=p->progress_at||
           r.along_mm<p->best_mm||r.along_mm-p->best_mm<50)return PC_IGNORED;
        p->best_mm=r.along_mm;p->progress_at=r.at;p->receipt_at=r.at;return PC_ADVANCED;
    }
    if(r.kind!=PC_DONE&&r.kind!=PC_FAILED&&r.kind!=PC_RELEASED)return PC_IGNORED;
    pc_result outcome=PC_OBSOLETE;
    if(running&&r.kind!=PC_RELEASED)outcome=r.kind==PC_DONE?PC_COMPLETED:PC_FAILURE;
    if(outcome==PC_COMPLETED&&moving(p->offer.goal)&&!cue_eq(r.route,p->offer.goal.cue))outcome=PC_FAILURE;
    if(r.kind==PC_RELEASED&&p->phase!=PC_DRAINING)outcome=PC_FAILURE;
    p->receipt_at=r.at;p->phase=r.quiet?PC_EMPTY:PC_DRAINING;return outcome;
}
bool pc_policy_init(pc_policy *b,pc_port *p,pc_scope s){
    memset(b,0,sizeof *b);b->scope=s;b->live=true;b->last_at=b->observed_at=b->envelope_at=b->miss_at=
        b->episode_at=b->lost_at=b->watch_since=PC_MS_NONE;b->status=PC_NO_OWNER;
    if(!scope_eq(s,p->owner)||p->dead||p->stock||p->claim||p->next_claim==UINT64_MAX)return false;
    p->claim=++p->next_claim;b->claim=p->claim;b->status=PC_READY;return true;
}
static bool active(const pc_policy *b,const pc_port *p){return b->live&&!b->handoff&&current_owner(b,p);}
/* Successful moves borrow retry slots for a short cooldown. Reclaim them
 * before ranking new goals, without forgetting any actual failed attempt. */
static void expire_move_cooldowns(pc_policy *b){
    for(size_t i=0;i<PC_FAILURE_CAP;i++){
        pc_failure *f=&b->failures[i];
        if(f->used&&!f->failures&&moving(f->goal)&&b->now>=f->retry_at)f->used=false;
    }
}
static pc_failure *failure_slot(pc_policy *b,pc_goal g,bool create){
    pc_failure *vacant=NULL;
    for(size_t i=0;i<PC_FAILURE_CAP;i++){
        pc_failure *f=&b->failures[i];
        if(f->used&&goal_eq(f->goal,g))return f;
        if(!f->used&&!vacant)vacant=f;
    }
    if(create&&vacant){*vacant=(pc_failure){.used=true,.goal=g};return vacant;}
    return NULL;
}
static const pc_failure *failure_get(const pc_policy *b,pc_goal g,bool *full){
    *full=true;
    for(size_t i=0;i<PC_FAILURE_CAP;i++){
        const pc_failure *f=&b->failures[i];
        if(!f->used)*full=false;
        else if(goal_eq(f->goal,g))return f;
    }
    return NULL;
}
static uint8_t fails(const pc_policy *b,pc_goal g){
    bool full;const pc_failure *f=failure_get(b,g,&full);
    return f?f->failures:0;
}
static bool eligible(const pc_policy *b,pc_goal g){
    bool full;const pc_failure *f=failure_get(b,g,&full);
    return f?(f->failures<2&&b->now>=f->retry_at):(!full||g.kind==PC_OBSERVE);
}
static void fail(pc_policy *b,pc_goal g){
    pc_failure *f=failure_slot(b,g,true);
    if(f){if(f->failures<2)f->failures++;f->retry_at=future(b->now,COOLDOWN);}
}
static void stop(pc_policy *b,pc_port *p,bool failure){
    if(current_owner(b,p)&&p->lease_claim==b->claim&&drain(p)){
        if(failure)fail(b,p->offer.goal);
        b->have_challenger=false;
    }
}
bool pc_policy_end(pc_policy *b,pc_port *p){
    if(!current_owner(b,p))return false;
    p->dead=true;drain(p);b->live=false;b->status=PC_DEAD;return true;
}
bool pc_policy_stock(pc_policy *b,pc_port *p,bool permit){
    if(!permit||!b->live||!current_owner(b,p))return false;
    stop(b,p,false);b->handoff=true;b->status=PC_HANDOFF;
    if(p->phase!=PC_EMPTY)return false;
    p->stock=true;b->status=PC_STOCK;return true;
}
static pc_visit *visit(pc_policy *b,pc_cue c,bool create){
    pc_visit *free_slot=NULL,*old=NULL;
    for(size_t i=0;i<PC_MEMORY_CAP;i++){
        pc_visit *v=&b->visits[i];
        if(v->used&&cue_eq(v->cue,c))return v;
        if(!v->used&&!free_slot)free_slot=v;
        if(v->used&&(!old||v->inspected_at<old->inspected_at||
           (v->inspected_at==old->inspected_at&&cue_cmp(v->cue,old->cue)<0)))old=v;
    }
    if(!create)return NULL;
    pc_visit *v=free_slot?free_slot:old;
    if(v)*v=(pc_visit){.used=true,.cue=c,.inspected_at=PC_MS_NONE,.completed_at=PC_MS_NONE};
    return v;
}
static int64_t inspection(const pc_policy *b,pc_cue c){
    for(size_t i=0;i<PC_MEMORY_CAP;i++)if(b->visits[i].used&&cue_eq(b->visits[i].cue,c))return b->visits[i].inspected_at;
    return PC_MS_NONE;
}
static pc_memory *memory(pc_policy *b,pc_track who,pc_cue c,bool create){
    pc_memory *vacant=NULL,*old=NULL;
    for(size_t i=0;i<PC_MEMORY_CAP;i++){
        pc_memory *m=&b->memory[i];
        if(m->used&&track_eq(m->who,who)&&cue_eq(m->cue,c))return m;
        if(!m->used&&!vacant)vacant=m;
        if(m->used&&(!old||m->at<old->at))old=m;
    }
    if(!create)return NULL;
    pc_memory *m=vacant?vacant:old;
    if(m)*m=(pc_memory){.used=true,.who=who,.cue=c,.at=PC_MS_NONE};
    return m;
}
static pc_lifetime *life_slot(pc_policy *b,uint32_t slot){
    pc_lifetime *vacant=NULL;
    for(size_t i=0;i<PC_TRACK_CAP;i++){
        pc_lifetime *l=&b->known[i];
        if(l->used&&l->slot==slot)return l;
        if(!l->used&&!vacant)vacant=l;
    }
    return vacant;
}
static void update_belief(pc_policy *b,pc_sight s){
    if(b->visible&&!recent(b->now,b->observed_at,FRESH))b->visible=false;
    if(s.kind!=PC_SEEN&&s.kind!=PC_MISS&&s.kind!=PC_UNCHECKED)return;
    if(!scope_eq(b->scope,s.observer)||(b->have_envelope&&s.seq<=b->seq)||s.at<=b->envelope_at||
       !recent(b->now,s.at,FRESH))return;
    b->have_envelope=true;b->seq=s.seq;b->envelope_at=s.at;
    if(s.kind==PC_MISS){b->visible=false;b->miss_at=s.at;b->observed_at=s.at;return;}
    if(s.kind!=PC_SEEN||!cue_valid(s.cue)||!s.target.birth||s.target.scene!=b->scope.scene||s.target.round!=b->scope.round)return;
    pc_lifetime *l=life_slot(b,s.target.slot);
    if(!l||(l->used&&s.target.birth<l->birth))return;
    bool fresh_life=!l->used||s.target.birth>l->birth;
    *l=(pc_lifetime){.used=true,.slot=s.target.slot,.birth=s.target.birth};
    bool episode=!b->visible||!track_eq(b->track,s.target);
    if(episode){
        if(fresh_life||(b->miss_at>b->last_at&&elapsed(s.at,b->last_at,FRESH))){
            if(b->encounter<UINT64_MAX)b->encounter++;
        }
        if(b->episodes<UINT64_MAX)b->episodes++;
        b->episode_at=s.at;
    }
    pc_memory *m=memory(b,s.target,s.cue,episode);
    if(m){if(episode&&m->count<8)m->count++;m->at=s.at;}
    b->visible=true;b->track=s.target;b->last_track=s.target;b->last=s.cue;
    b->have_last=true;b->observed_at=b->last_at=s.at;
}
bool pc_reaction_ready(const pc_policy *b,int64_t now){return b->visible&&recent(now,b->observed_at,FRESH)&&elapsed(now,b->episode_at,REACTION);}
static int64_t estimate(const pc_policy *b,int64_t now,pc_cue *out){
    *out=NO_CUE;
    if(!b->have_last||!recent(now,b->last_at,TRACE_TTL))return PC_MS_NONE;
    const pc_memory *best=NULL;
    for(size_t i=0;i<PC_MEMORY_CAP;i++){
        const pc_memory *m=&b->memory[i];
        if(!m->used||m->count<=1||!track_eq(m->who,b->last_track)||!recent(now,m->at,TRACE_TTL)||
           inspection(b,m->cue)>=m->at)continue;
        if(!best||m->count>best->count||(m->count==best->count&&cue_cmp(m->cue,best->cue)<0))best=m;
    }
    if(best){*out=best->cue;return best->at;}
    if(inspection(b,b->last)<b->last_at){*out=b->last;return b->last_at;}
    return PC_MS_NONE;
}
pc_cue pc_estimate(const pc_policy *b,int64_t now){pc_cue c;estimate(b,now,&c);return c;}

pc_result pc_policy_receipt(pc_policy *b,pc_port *p,pc_receipt r){
    if(p->phase==PC_EMPTY||!token_eq(r.token,p->offer.token)||p->lease_claim!=b->claim||
       !scope_eq(b->scope,p->offer.token.owner))return PC_IGNORED;
    if(active(b,p)&&r.at>b->now)return PC_FUTURE;
    pc_offer old=p->offer;
    pc_result result=pc_port_receipt(p,r);
    if(!active(b,p)||(local_response(old.goal)&&old.encounter!=b->encounter))return result;
    if(result==PC_COMPLETED&&moving(old.goal)){
        if(old.goal.kind==PC_INSPECT){
            pc_visit *v=visit(b,old.goal.cue,true);
            if(v&&r.empty&&r.at>v->inspected_at)v->inspected_at=r.at;
            if(v&&old.evidence_at>=0)v->completed_at=old.evidence_at;
        } else b->rotor=old.goal.cue;
        pc_failure *f=failure_slot(b,old.goal,true);
        if(f)f->retry_at=future(b->now,600);
    }
    if(result==PC_FAILURE)fail(b,old.goal);
    return result;
}

typedef struct {pc_goal best; int value,current; bool have;} choices;
static void consider(choices *c,const pc_policy *b,const pc_port *p,pc_goal g,int score){
    if(!eligible(b,g))return;
    if(p->phase!=PC_EMPTY&&goal_eq(g,p->offer.goal))c->current=score;
    if(!c->have||score>c->value||
       (score==c->value&&(g.kind<c->best.kind||(g.kind==c->best.kind&&cue_cmp(g.cue,c->best.cue)<0)))){
        c->have=true;c->best=g;c->value=score;
    }
}
static size_t routes(pc_cue *out,const pc_snapshot *in){
    if(in->route_count>PC_ROUTE_CAP)return 0;
    size_t n=0;
    for(size_t i=0;i<in->route_count;i++){
        pc_cue c=in->routes[i];if(!cue_valid(c))continue;
        size_t pos=0;
        while(pos<n&&cue_cmp(out[pos],c)<0)pos++;
        if(pos<n&&cue_eq(out[pos],c))continue;
        memmove(out+pos+1,out+pos,(n-pos)*sizeof *out);out[pos]=c;n++;
    }
    return n;
}
bool pc_policy_tick(pc_policy *b,pc_port *p,const pc_snapshot *in,pc_offer *out){
    if(!active(b,p))return false;
    if(in->now<b->now||!pc_port_advance(p,in->now)){stop(b,p,false);b->status=PC_BLOCKED_CLOCK;return false;}
    b->now=in->now;b->status=PC_READY;
    expire_move_cooldowns(b);
    if(b->urgent&&!in->urgent){
        pc_failure *f=failure_slot(b,(pc_goal){PC_RECOVER,NO_CUE},false);if(f)f->used=false;
    }
    b->urgent=in->urgent;
    bool old=b->visible;
    update_belief(b,in->sight);
    if(b->response_revision!=b->encounter){
        b->response_revision=b->encounter;
        for(size_t i=0;i<PC_FAILURE_CAP;i++)
            if(b->failures[i].used&&local_response(b->failures[i].goal))b->failures[i].used=false;
    }
    if(old&&!b->visible)b->lost_at=b->now;
    if(b->visible)b->lost_at=PC_MS_NONE;
    pc_cue guess=NO_CUE;
    int64_t hint=b->visible?PC_MS_NONE:estimate(b,b->now,&guess);
    if(!cue_eq(guess,b->watch)){b->watch=guess;b->watch_since=cue_valid(guess)?(b->lost_at>=0?b->lost_at:hint):PC_MS_NONE;}
    choices c={.current=-1};
    if(in->urgent){
        pc_goal g={PC_RECOVER,NO_CUE};
        if(fails(b,g)>=2){b->status=PC_BLOCKED_URGENT;consider(&c,b,p,(pc_goal){PC_OBSERVE,NO_CUE},1);}
        else consider(&c,b,p,g,100);
    } else if(b->visible){
        pc_goal g={pc_reaction_ready(b,b->now)?PC_RESPOND:PC_NOTICE,b->last};
        if(fails(b,g)>=2)b->status=PC_BLOCKED_GOAL;
        consider(&c,b,p,g,90);consider(&c,b,p,(pc_goal){PC_OBSERVE,NO_CUE},1);
    } else {
        pc_cue sorted[PC_ROUTE_CAP];size_t n=routes(sorted,in);
        if(cue_valid(guess)){
            if(b->watch_since>=0&&!elapsed(b->now,b->watch_since,600))consider(&c,b,p,(pc_goal){PC_WATCH,guess},85);
            const pc_visit *v=visit(b,guess,false);
            if(!v||hint>v->completed_at)for(size_t i=0;i<n;i++)
                if(cue_eq(guess,sorted[i]))consider(&c,b,p,(pc_goal){PC_INSPECT,guess},75);
        }
        size_t start=0;
        if(cue_valid(b->rotor)){while(start<n&&cue_cmp(sorted[start],b->rotor)<=0)start++;if(start==n)start=0;}
        int rank=0;
        for(size_t i=0;i<n;i++){
            pc_goal g={PC_ROAM,sorted[(start+i)%n]};
            if(eligible(b,g)){consider(&c,b,p,g,30-rank);rank++;}
        }
        consider(&c,b,p,(pc_goal){PC_OBSERVE,NO_CUE},1);
    }
    if(p->phase!=PC_EMPTY){
        if(p->lease_claim!=b->claim||p->phase==PC_DRAINING)return false;
        pc_goal g=p->offer.goal;
        if(c.current<0||(local_response(g)&&p->offer.encounter!=b->response_revision))stop(b,p,false);
        else if(timed_out(p,b->now))stop(b,p,true);
        else if(c.have&&!goal_eq(c.best,g)&&c.value>=c.current+MARGIN){
            if(!b->have_challenger||!goal_eq(b->challenger,c.best)||!recent(b->now,b->challenger_last,FRESH)){
                b->challenger=c.best;b->challenger_first=b->challenger_last=b->now;b->have_challenger=true;
            }else{
                b->challenger_last=b->now;
                if(elapsed(b->now,b->challenger_first,PERSIST)&&elapsed(b->now,p->offer.at,MIN_HOLD))stop(b,p,false);
            }
        }else b->have_challenger=false;
        return false;
    }
    if(c.have){b->have_challenger=false;return offer(b,p,c.best,c.best.kind==PC_INSPECT?hint:PC_MS_NONE,out);}
    if(b->status==PC_READY)b->status=PC_BLOCKED_GOAL;
    return false;
}
