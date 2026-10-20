/* E3 diagnostic: exact original ARM32 build, GR-team Sakura only.
 * Managed references in persistent native state are IL2CPP GC handles.
 * Unity physics/navigation, Android loader and visual compatibility need phone tests.
 */
typedef unsigned int U;
typedef unsigned char B;
typedef struct { float x,y,z; } V;
typedef struct {
    U id,bot,knife,controller;
    float offset,next_hop,hop_start,next_action;
    U hopping,reserved[3];
} State;
typedef struct {
    U knife,controller,td,hud,run,over;
    U get_offset,set_offset,on_mesh,get_controller,animator_method;
    int mode;
    U ready,equips,chases,hops,error;
    float next_hud;
    U reserved[6];
    State bots[64];
} Global;
_Static_assert(sizeof(State)==48,"state ABI");
_Static_assert(sizeof(Global)<=8192,"owned BSS bound");
#define F(T,p,o) (*(T *)((char *)(p)+(o)))
#define CALL(T,r) ((T)(base+(r)))
#define G ((Global *)(base+0x107f900u))

static int live(void *p,U base){return p && CALL(int(*)(void*,void*),0x579c60)(p,0);}
static U hold(void *p,U base){return p?CALL(U(*)(void*,int),0x1dabd4)(p,0):0;}
static void *get(U h,U base){return h?CALL(void*(*)(U),0x1dabdc)(h):0;}
static void drop(U h,U base){if(h)CALL(void(*)(U),0x1dac20)(h);}
static float now(U base){return CALL(float(*)(void*),0x431430)(0);}
static int team(U base){return G->mode==1 || G->mode==7;}
static V pos(void *obj,U base,int component){
    void *tr=CALL(void*(*)(void*,void*),component?0x570184:0x5748c0)(obj,0);
    return CALL(V(*)(void*,void*),0x432328)(tr,0);
}
static void *tr(void *obj,U base,int component){return CALL(void*(*)(void*,void*),component?0x570184:0x5748c0)(obj,0);}
static int finite(float v){return v>-100000.f && v<100000.f;}
static int finite_v(V v){return finite(v.x)&&finite(v.y)&&finite(v.z);}
static float sq(float v){return v*v;}
static void active(void *o,int yes,U base){if(live(o,base))CALL(void(*)(void*,int,void*),0x574a08)(o,yes,0);}
static void destroy(void *o,U base){if(live(o,base))CALL(void(*)(void*,void*),0x585468)(o,0);}
static void anim_bool(void *a,U handle,int yes,U base){
    void *s=get(handle,base);if(live(a,base)&&s)CALL(void(*)(void*,void*,int,void*),0xcae6c0)(a,s,yes,0);
}
static void *element(void *a,int n){return a && F(U,a,0xc)>(U)n?F(void*,a,0x10+4*n):0;}
static int name_is(void *o,const unsigned short *want,U n,int prefix,U base){
    if(!live(o,base))return 0;
    void *s=CALL(void*(*)(void*,void*),0x582694)(o,0);
    if(!s || F(U,s,8)<n || (!prefix && F(U,s,8)!=n))return 0;
    for(U i=0;i<n;i++)if(F(unsigned short,s,12+2*i)!=want[i])return 0;
    return 1;
}
static const unsigned short sakura[]={0x6a31,0x2d,0x47,0x52};
static const unsigned short dragon[]={0x5c60,0x9f99};
static int ended(U base){void *td=get(G->td,base);return !live(td,base)||F(B,td,0xbb);}
static State *by_id(U id,U base){
    if(!id)return 0;
    for(U i=0;i<64;i++)if(G->bots[i].id==id)return G->bots+i;
    return 0;
}
static U ident(void *o,U base){return live(o,base)?CALL(U(*)(void*,void*),0x56eab8)(o,0):0;}
static State *by_bot(void *bot,U base){return bot?by_id(ident(F(void*,bot,0x48),base),base):0;}
static void reset_state(State *s,U base){
    void *bot=get(s->bot,base);
    if(live(bot,base)){
        void *agent=F(void*,bot,0xc),*anim=F(void*,bot,0x18),*control=get(s->controller,base);
        if(live(agent,base)&&G->set_offset)((void(*)(void*,float))G->set_offset)(agent,s->offset);
        if(live(anim,base)&&live(control,base)){
            CALL(void(*)(void*,void*,void*),0xcaee1c)(anim,control,0);
            void *hp=F(void*,bot,0x50);
            if(hp && F(int,hp,0xc)<=0)anim_bool(anim,G->over,1,base);
        }
        active(F(void*,bot,0x5c),1,base);
    }
    destroy(get(s->knife,base),base);
    drop(s->knife,base);drop(s->controller,base);drop(s->bot,base);
    volatile U *w=(volatile U*)s;for(U i=0;i<sizeof(State)/4;i++)w[i]=0;
}
static void reset(U base){
    for(U i=0;i<64;i++)if(G->bots[i].id)reset_state(G->bots+i,base);
    void *hud=get(G->hud,base);
    if(live(hud,base))destroy(CALL(void*(*)(void*,void*),0x5701d4)(hud,0),base);
    drop(G->hud,base);drop(G->knife,base);drop(G->controller,base);drop(G->td,base);drop(G->run,base);drop(G->over,base);
    volatile U *w=(volatile U*)G;for(U i=0;i<sizeof(Global)/4;i++)w[i]=0;
    G->mode=-1;
}

/* Original moskket.Start entry, before unused-mode objects are destroyed. */
__attribute__((visibility("hidden")))
void e3_mode_pre(void *mode,U base){
    reset(base);
    void *td=F(void*,mode,0x14),*dz=F(void*,mode,0x6c);
    if(!live(td,base)||!live(dz,base)){G->error=1;return;}
    G->td=hold(td,base);
    G->get_offset=(U)CALL(void*(*)(const char*),0x1da2dc)("UnityEngine.AI.NavMeshAgent::get_baseOffset");
    G->set_offset=(U)CALL(void*(*)(const char*),0x1da2dc)("UnityEngine.AI.NavMeshAgent::set_baseOffset");
    G->on_mesh=(U)CALL(void*(*)(const char*),0x1da2dc)("UnityEngine.AI.NavMeshAgent::get_isOnNavMesh");
    G->get_controller=(U)CALL(void*(*)(const char*),0x1da2dc)("UnityEngine.Animator::get_runtimeAnimatorController");
    if(!G->get_offset||!G->set_offset||!G->on_mesh||!G->get_controller){G->error=2;return;}
    void *candidate=element(F(void*,td,0x34),4),*melee=element(F(void*,dz,0x2c),7),*knife=element(F(void*,dz,0x10),0);
    if(!name_is(candidate,sakura,4,0,base)||!name_is(melee,sakura,4,0,base)||!name_is(knife,dragon,2,0,base)){G->error=3;return;}
    U *slot=*(U**)(base+0xff0660u);
    if(!slot){G->error=4;return;}
    CALL(void(*)(U*),0x25d980)(slot);
    if(!*slot||(*slot&1u)){G->error=4;return;}
    G->animator_method=*slot;
    void *anim=CALL(void*(*)(void*,void*),0x6a9728)(melee,(void*)*slot);
    if(!live(anim,base)){G->error=5;return;}
    void *control=((void*(*)(void*))G->get_controller)(anim);
    if(!live(control,base)){G->error=5;return;}
    G->knife=hold(knife,base);G->controller=hold(control,base);
    G->run=hold(CALL(void*(*)(const char*),0x1dad84)("run"),base);
    G->over=hold(CALL(void*(*)(const char*),0x1dad84)("over"),base);
    if(!G->knife||!G->controller||!G->run||!G->over){G->error=6;return;}
    G->ready=1;
}
/* Original moskket.Start normal return; the stt reference has now been bound. */
__attribute__((visibility("hidden")))
void e3_mode_post(void *mode,U base){void *s=F(void*,mode,0xc);if(s)G->mode=F(int,s,0x10);}

/* Called instead of the original Random.Range at GR character choices only. */
__attribute__((visibility("hidden")))
int e3_pick(int low,int high,void *method,U base){
    int original=CALL(int(*)(int,int,void*),0x41f964)(low,high,method);
    return G->ready&&team(base)&&low==0&&high==10?4:original;
}

/* After original GRais.Start has initialized all its original dependencies. */
__attribute__((visibility("hidden")))
void e3_start(void *bot,U base){
    if(!G->ready||!team(base)||ended(base))return;
    void *go=CALL(void*(*)(void*,void*),0x5701d4)(bot,0);
    if(!name_is(go,sakura,4,1,base))return;
    void *cess=F(void*,bot,0x48),*agent=F(void*,bot,0xc),*anim=F(void*,bot,0x18),*hand=F(void*,bot,0x60),*gun=F(void*,bot,0x5c);
    U id=ident(cess,base);if(!id||!live(agent,base)||!live(anim,base)||!live(hand,base)||!live(gun,base))return;
    State *s=by_id(id,base);if(s)reset_state(s,base);
    for(U i=0;i<64;i++)if(!G->bots[i].id){s=G->bots+i;break;}
    if(!s)return;
    void *control=((void*(*)(void*))G->get_controller)(anim),*source=get(G->knife,base),*new_control=get(G->controller,base);
    if(!live(control,base)||!live(source,base)||!live(new_control,base))return;
    float offset=((float(*)(void*))G->get_offset)(agent);
    if(!(offset>-10.f&&offset<10.f))return;
    void *knife=CALL(void*(*)(void*,void*),0x585070)(source,0);
    if(!live(knife,base))return;
    s->id=id;s->bot=hold(bot,base);s->knife=hold(knife,base);s->controller=hold(control,base);s->offset=offset;
    if(!s->bot||!s->knife||!s->controller){reset_state(s,base);return;}
    active(knife,0,base);
    void *kt=tr(knife,base,0),*ht=tr(hand,base,0);
    CALL(void(*)(void*,void*,int,void*),0x433378)(kt,ht,0,0);
    CALL(void(*)(void*,V,void*),0x433050)(kt,(V){-1.f,-1.f,-1.f},0);
    CALL(void(*)(void*,V,void*),0x432590)(kt,(V){-.0413f,.1248f,.0461f},0);
    CALL(void(*)(void*,V,void*),0x43295c)(kt,(V){-3.48f,6.45f,20.08f},0);
    CALL(void(*)(void*,void*,void*),0xcaee1c)(anim,new_control,0);
    anim_bool(anim,G->run,0,base);anim_bool(anim,G->over,0,base);
    active(gun,0,base);active(knife,1,base);
    s->next_hop=now(base)+.4f+(float)(id&7u)*.09f;
    G->equips++;
}

/* Return 1 only for successfully equipped demo instances; others run originals. */
__attribute__((visibility("hidden")))
int e3_intercept(void *bot,U base){
    State *s=by_bot(bot,base);if(!s)return 0;
    void *hp=F(void*,bot,0x50);
    if(!G->ready||!team(base)||ended(base)||!hp||F(int,hp,0xc)<=0){reset_state(s,base);return 0;}
    return 1;
}

/* Original cess.Update entry: a frame tick before its original modulo-ten gate. */
__attribute__((visibility("hidden")))
void e3_frame(void *cess,U base){
    if(!G->ready||!team(base))return;
    State *s=by_id(ident(cess,base),base);if(!s)return;
    void *bot=get(s->bot,base);
    if(!live(bot,base)){reset_state(s,base);return;}
    if(!e3_intercept(bot,base))return;
    void *agent=F(void*,bot,0xc),*anim=F(void*,bot,0x18);
    if(!live(agent,base)||!CALL(int(*)(void*,void*),0x56a670)(agent,0))return;
    float t=now(base);
    int navigable=((int(*)(void*))G->on_mesh)(agent);
    int link=CALL(int(*)(void*,void*),0xcc5804)(agent,0);
    void *fdis=F(void*,bot,0x4c),*enemy=0;
    if(fdis&&(F(B,fdis,0x1c)||F(B,fdis,0x1d)))enemy=F(void*,fdis,0xc);
    int visible=live(enemy,base),moving=0;
    V own={0,0,0},seen={0,0,0};
    if(visible){
        own=pos(bot,base,1);seen=pos(enemy,base,0);
        visible=finite_v(own)&&finite_v(seen);
        moving=visible&&(sq(own.x-seen.x)+sq(own.z-seen.z)>3.24f);
    }
    if(navigable&&!link&&t>=s->next_action){
        s->next_action=t+.35f;
        if(visible){
            if(moving){
                if(CALL(int(*)(void*,V,void*),0xcc55d4)(agent,seen,0))G->chases++;
                CALL(void(*)(void*,float,void*),0xcc5a74)(agent,6.f,0);
            }else CALL(void(*)(void*,float,void*),0xcc5a74)(agent,0.f,0);
            anim_bool(anim,G->run,moving,base);
            if(moving){void *target_tr=tr(enemy,base,0);CALL(void(*)(void*,void*,float,void*),0xd19668)(bot,target_tr,240.f,0);}
        }else{
            F(int,bot,0x2c)=0;
            CALL(void(*)(void*,void*),0xd18a84)(bot,0);
            CALL(void(*)(void*,float,void*),0xcc5a74)(agent,F(float,bot,0x34),0);
        }
    }
    if(s->hopping){
        float phase=(t-s->hop_start)/.65f;
        if(!navigable||link||phase>=1.f||phase<0.f){
            ((void(*)(void*,float))G->set_offset)(agent,s->offset);s->hopping=0;
        }else ((void(*)(void*,float))G->set_offset)(agent,s->offset+3.2f*phase*(1.f-phase));
    }else if(visible&&moving&&navigable&&!link&&t>=s->next_hop
        && !CALL(int(*)(void*,void*),0xcc58a4)(agent,0)
        && CALL(int(*)(void*,void*),0xcc5854)(agent,0)){
        V velocity=CALL(V(*)(void*,void*),0xcc56dc)(agent,0);
        if(sq(velocity.x)+sq(velocity.z)>.04f){s->hopping=1;s->hop_start=t;s->next_hop=t+1.6f;G->hops++;}
    }
}

static char *text(char *p,const char *s){while(*s)*p++=*s++;return p;}
static char *number(char *p,U n){
    if(n>9999)n=9999;
    const U divisors[]={1000,100,10,1};
    for(U i=0;i<4;i++){U digit=0;while(n>=divisors[i]){n-=divisors[i];digit++;}*p++=(char)('0'+digit);}
    return p;
}
/* TD owns a separate cloned text indicator; original labels/score fields untouched. */
__attribute__((visibility("hidden")))
void e3_hud(void *td,U base){
    if(!team(base))return;
    float t=now(base);if(t<G->next_hud)return;G->next_hud=t+.5f;
    U count=0;
    for(U i=0;i<64;i++)if(G->bots[i].id){
        if(!live(get(G->bots[i].bot,base),base))reset_state(G->bots+i,base);else count++;
    }
    void *label=get(G->hud,base);
    if(!live(label,base)){
        void *original=F(void*,td,0x60);if(!live(original,base))return;
        label=CALL(void*(*)(void*,void*),0x585070)(original,0);if(!live(label,base))return;
        G->hud=hold(label,base);if(!G->hud){destroy(CALL(void*(*)(void*,void*),0x5701d4)(label,0),base);return;}
        void *ot=tr(original,base,1),*nt=tr(label,base,1);
        void *parent=CALL(void*(*)(void*,void*),0x423bfc)(ot,0);
        CALL(void(*)(void*,void*,int,void*),0x433378)(nt,parent,0,0);
        V point=CALL(V(*)(void*,void*),0x4324b8)(ot,0);point.x-=130.f;point.y-=44.f;
        CALL(void(*)(void*,V,void*),0x432590)(nt,point,0);
        CALL(void(*)(void*,int,void*),0xb5e0cc)(label,1,0);
        CALL(void(*)(void*,int,void*),0xb5e4c0)(label,1,0);
        CALL(void(*)(void*,int,void*),0xb5e550)(label,1,0);
        CALL(void(*)(void*,int,void*),0xb5e430)(label,18,0);
        CALL(void(*)(void*,int,void*),0xb5e31c)(label,0,0);
    }
    char buf[180],*p=buf;
    p=text(p,"<color=#00ff66>E3 TEAM KNIFE / GR ONLY\nACTIVE ");p=number(p,count);
    p=text(p," EQUIP ");p=number(p,G->equips);p=text(p,"\nCHASE ");p=number(p,G->chases);
    p=text(p," HOP ");p=number(p,G->hops);p=text(p," ASSET ");p=number(p,G->ready);
    p=text(p," ERR ");p=number(p,G->error);p=text(p,"</color>");*p=0;
    void *s=CALL(void*(*)(const char*),0x1dad84)(buf);
    if(s)CALL(void(*)(void*,void*,void*),0xb5dfd4)(label,s,0);
}
