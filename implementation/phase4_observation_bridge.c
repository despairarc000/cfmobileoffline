#include "phase4_observation_bridge.h"
#include <limits.h>
#include <string.h>

static uint16_t get16(const uint8_t *p){return (uint16_t)((uint16_t)p[0]|(uint16_t)((uint16_t)p[1]<<8));}
static uint32_t get32(const uint8_t *p){return (uint32_t)p[0]|((uint32_t)p[1]<<8)|((uint32_t)p[2]<<16)|((uint32_t)p[3]<<24);}
static uint64_t get64(const uint8_t *p){return (uint64_t)get32(p)|((uint64_t)get32(p+4)<<32);}
static int64_t pos_mm(const uint8_t *p){uint32_t n=get32(p);return n<=INT32_MAX?(int64_t)n:(int64_t)n-INT64_C(4294967296);}
static bool scope_eq(pc_scope a,pc_scope b){return a.scene==b.scene&&a.round==b.round&&a.slot==b.slot&&a.birth==b.birth&&a.epoch==b.epoch;}
static bool track_eq(pc_track a,pc_track b){return a.scene==b.scene&&a.round==b.round&&a.slot==b.slot&&a.birth==b.birth;}
static bool cue_eq(pc_cue a,pc_cue b){return a.id==b.id&&a.surface==b.surface;}
static bool cue_valid(pc_cue a){return a.id&&a.surface;}
static bool live_owner(const pco_bridge *a,const pc_policy *b,const pc_port *p){
    return a->claim&&a->claim==b->claim&&a->claim==p->claim&&scope_eq(a->owner,b->scope)&&
           scope_eq(a->owner,p->owner)&&b->live&&!b->handoff&&!p->dead&&!p->stock;
}
bool pco_bridge_init(pco_bridge *a,const pc_policy *b,const pc_port *p){
    if(!a||!b||!p||!b->scope.scene||!b->scope.round||!b->scope.birth||!b->scope.epoch||
       !b->claim||b->claim!=p->claim||!scope_eq(b->scope,p->owner)||!b->live||b->handoff||p->dead||p->stock||
       b->have_envelope||b->have_last)return false;
    memset(a,0,sizeof *a);a->owner=b->scope;a->claim=b->claim;
    a->last_delivery=a->last_origin=PC_MS_NONE;return true;
}
static bool target_scope(const pco_bridge *a,pc_track t){
    return a->claim&&t.scene==a->owner.scene&&t.round==a->owner.round&&t.slot!=a->owner.slot&&t.birth!=0;
}
static pco_target *slot(pco_bridge *a,uint32_t key){
    pco_target *vacant=NULL;
    for(size_t i=0;i<PC_TRACK_CAP;i++){
        pco_target *t=&a->targets[i];
        if(t->used&&t->life.slot==key)return t;
        if(!t->used&&!vacant)vacant=t;
    }
    return vacant;
}
static bool target_live(const pco_bridge *a,pc_track life){
    for(size_t i=0;i<PC_TRACK_CAP;i++){
        const pco_target *t=&a->targets[i];
        if(t->used&&t->live&&track_eq(t->life,life))return true;
    }
    return false;
}
bool pco_target_bind(pco_bridge *a,pc_track life){
    if(!a||!target_scope(a,life))return false;
    pco_target *t=slot(a,life.slot);
    if(!t||(t->used&&(t->live||life.birth<=t->life.birth)))return false;
    *t=(pco_target){.used=true,.live=true,.life=life};return true;
}
bool pco_target_retire(pco_bridge *a,pc_track life){
    if(!a||!target_scope(a,life))return false;
    pco_target *t=slot(a,life.slot);
    if(!t||!t->used||!t->live||!track_eq(life,t->life))return false;
    t->live=false;return true;
}
static bool same_routes(const pco_route_view *a,const pco_route_view *b){
    if(a->count!=b->count||a->observed_at!=b->observed_at)return false;
    for(size_t i=0;i<a->count;i++)if(!cue_eq(a->cues[i],b->cues[i]))return false;
    return true;
}
static bool route_snapshot(pco_bridge *a,const pco_route_view *r,int64_t now,pc_snapshot *snap){
    if(!r||r->version!=PCO_VERSION||!r->complete||!scope_eq(r->owner,a->owner)||!r->revision||
       r->observed_at<0||r->observed_at>now||now-r->observed_at>PCO_ROUTE_TTL_MS||r->count>PC_ROUTE_CAP)return false;
    for(size_t i=0;i<r->count;i++){
        if(!cue_valid(r->cues[i]))return false;
        for(size_t j=0;j<i;j++)if(cue_eq(r->cues[i],r->cues[j]))return false;
    }
    if(a->have_routes){
        if(r->revision<a->last_routes.revision||r->observed_at<a->last_routes.observed_at)return false;
        if(r->revision==a->last_routes.revision&&!same_routes(r,&a->last_routes))return false;
    }
    a->have_routes=true;a->last_routes=*r;
    snap->route_count=r->count;
    memcpy(snap->routes,r->cues,r->count*sizeof r->cues[0]);return true;
}
pco_step_result pco_step(pco_bridge *a,pc_policy *b,pc_port *p,const uint8_t *w,size_t len,int64_t now,
                         const pco_route_view *routes,bool urgent){
    pco_step_result out={.observation=PCO_BAD};
    if(!a||!b||!p||!w||len!=PCO_WIRE_BYTES||!live_owner(a,b,p)||now<0||now<b->now||now<p->now)return out;
    if(get32(w)!=PCO_MAGIC||get16(w+4)!=PCO_VERSION||get16(w+6)!=PCO_WIRE_BYTES||
       get32(w+36)!=0||get32(w+108)!=0)return out;
    uint32_t k=get32(w+8),flags=get32(w+12);
    pc_scope obs={get32(w+16),get32(w+20),get32(w+24),get32(w+28),get32(w+32)};
    uint64_t seq=get64(w+40),start=get64(w+48),origin=get64(w+56),delivery=get64(w+64);
    if(!scope_eq(obs,a->owner)||!seq||delivery!=(uint64_t)now||start>delivery)return out;
    bool direct=k==PCO_ACCEPTED,negative=k==PCO_NO_MATCH,timed=direct||negative;
    if(k>PCO_PARTIAL)return out;
    const uint32_t required=direct?PCO_POS_FLAGS:negative?PCO_NEG_FLAGS:(k==PCO_EMPTY||k==PCO_EPHEMERAL)?PCO_COMPLETE:0;
    if(flags!=required)return out;
    if(timed?(origin<start||origin>delivery):origin!=UINT64_MAX)return out;
    pc_track target={get32(w+72),get32(w+76),get32(w+80),get32(w+84)};
    pc_cue cue={get32(w+88),get32(w+92)};
    if(timed){
        if(!target_scope(a,target))return out;
        if(direct?!cue_valid(cue):cue.id!=0||cue.surface!=0)return out;
    }else if(target.scene||target.round||target.slot||target.birth||cue.id||cue.surface)return out;
    for(size_t i=96;i<=104;i+=4){
        int64_t q=pos_mm(w+i);
        if(direct?(q < -PCO_POS_BOUND_MM||q > PCO_POS_BOUND_MM):q!=0)return out;
    }
    if((a->have_scan&&(seq<=a->last_seq||start<(uint64_t)a->last_delivery))||
       (timed&&a->last_origin>=0&&origin<=(uint64_t)a->last_origin)){
        out.observation=PCO_DUPLICATE_OR_LATE;return out;
    }
    a->have_scan=true;a->last_seq=seq;a->last_delivery=now;
    if(timed)a->last_origin=(int64_t)origin;
    out.observation=PCO_NO_UPDATE;
    pc_snapshot snap={.now=now,.urgent=urgent};
    /* A witnessed target retirement revokes that exact positive identity independently
     * of scan classification. This is not a checked negative and never changes miss time.
     * Preserve unrelated observations. Existing executor still owns cancellation/drain. */
    if(b->have_last&&!target_live(a,b->last_track)){b->visible=false;b->have_last=false;}
    if(timed&&delivery-origin<=PCO_OBS_TTL_MS&&target_live(a,target)){
        if(direct){
            snap.sight=(pc_sight){.kind=PC_SEEN,.observer=a->owner,.target=target,.cue=cue,.seq=seq,.at=(int64_t)origin};
            out.observation=PCO_POS_UPDATE;
        }else if(b->have_last&&track_eq(b->last_track,target)){
            snap.sight=(pc_sight){.kind=PC_MISS,.observer=a->owner,.target=target,.seq=seq,.at=(int64_t)origin};
            out.observation=PCO_NEG_UPDATE;
        }
    }
    /* Route validity cannot be inferred from target position or the observation type. */
    out.routes_valid=route_snapshot(a,routes,now,&snap);
    out.offered=pc_policy_tick(b,p,&snap,&out.offer);
    return out;
}
