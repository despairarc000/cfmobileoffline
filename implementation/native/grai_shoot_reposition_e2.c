/* E2 laboratory policy. Exact ARMv7 IL2CPP build only; no Android success claim.
 * All API addresses below are RVAs, added to the runtime load bias from ARM stubs.
 * Unity calls use the observed soft-float AAPCS and explicit hidden MethodInfo.
 */
typedef unsigned int U;
typedef struct { float x,y,z; } V;
typedef struct { V position,normal; float distance; int mask,hit; } Hit;
typedef struct {
    U id; float touched; V enemy; float seen,until,next_attempt; V destination;
    int phase,shots,ammo; U reserved[2];
} State;
_Static_assert(sizeof(State)==64,"state layout");
enum { SHOOT, WAIT, MOVE };
#define FN(type,rva) ((type)(base+(rva)))
#define FIELD(type,p,off) (*(type *)((char *)(p)+(off)))
#define BSS_RVA 0x107f900u
#define COUNT 64

static float clock_now(U base) { return FN(float (*)(void *),0x431430)(0); }
static State *state_for(void *bot,U base,float now,int create) {
    U id=FN(int (*)(void *,void *),0x56eab8)(bot,0);
    State *table=(State *)(base+BSS_RVA),*free=0;
    if (!id) return 0;
    for (U i=0;i<COUNT;i++) {
        if (table[i].id==id) { table[i].touched=now;return table+i; }
        if (!free && (!table[i].id || now-table[i].touched>10.f)) free=table+i;
    }
    if (!create || !free) return 0;
    U *words=(U *)free;
    for (U i=0;i<sizeof(State)/4;i++) words[i]=0;
    free->id=id;free->touched=now;free->ammo=FIELD(int,bot,0x2c);
    return free;
}
static int alive(void *bot) {
    return FIELD(int,bot,0x44)>0 && !FIELD(unsigned char,bot,0x26);
}
static int ready(void *bot) { return FIELD(unsigned char,bot,0x3c)!=0; }
static void clear(State *s,void *bot) {
    s->phase=SHOOT;s->shots=0;s->seen=-100.f;s->ammo=FIELD(int,bot,0x2c);
}
static V position(void *obj,U base,int component) {
    void *tr=FN(void *(*)(void *,void *),component?0x570184:0x5748c0)(obj,0);
    return FN(V (*)(void *,void *),0x432328)(tr,0);
}
static float root(float x) { float out;__asm__("vsqrt.f32 %0,%1":"=t"(out):"t"(x));return out; }
static float square(float x) { return x*x; }
static int finite_v(V v) {
    return v.x>-1000000.f && v.x<1000000.f && v.y>-1000000.f && v.y<1000000.f && v.z>-1000000.f && v.z<1000000.f;
}
static float distance2(V a,V b) { return square(a.x-b.x)+square(a.y-b.y)+square(a.z-b.z); }
static void locomotion(void *bot,U base,int moving,V dest) {
    void *agent=FIELD(void *,bot,0xc),*anim=FIELD(void *,bot,0x10);
    FIELD(unsigned char,bot,0x14)=moving;
    FN(void (*)(void *,float,void *),0xcc5a74)(agent,moving?6.5f:0.f,0);
    /* Same resolved "run" string as Update at 0xCC928C (GOT then usage slot). */
    U *slot=*(U **)(base+0xff09e8);
    if (anim && slot && *slot && !(*slot&1u))
        FN(void (*)(void *,void *,int,void *),0xcae6c0)(anim,(void *)*slot,moving,0);
    if (moving) FN(void (*)(void *,V,void *),0xcc9e00)(bot,dest,0);
}
static int destination(void *agent,U base,V p) {
    return FN(int (*)(void *,V,void *),0xcc55d4)(agent,p,0);
}
static int choose(State *s,void *bot,U base,V own) {
    V away={own.x-s->enemy.x,0,own.z-s->enemy.z};
    float length=root(square(away.x)+square(away.z));
    if (!(length>.5f && length<500.f)) return 0;
    away.x/=length;away.z/=length;
    void *agent=FIELD(void *,bot,0xc);
    /* NavMeshAgent's class image also owns NavMeshPath in UnityEngine.AIModule. */
    void *klass=FIELD(void *,agent,0),*image=FIELD(void *,klass,0);
    void *path_class=FN(void *(*)(void *,const char *,const char *),0x1da330)(image,"UnityEngine.AI","NavMeshPath");
    if (!path_class) return 0;
    void *path=FN(void *(*)(void *),0x1dad00)(path_class);
    if (!path) return 0;
    FN(void (*)(void *,void *),0xcc5ae0)(path,0);
    V first={0,0,0};int have_first=0;
    for (int i=0;i<4;i++) {
        float back=i<2?4.8f:0.f,side=(i&1)?-4.f:4.f;
        if (i>=2) side*=1.5f;
        V p={own.x+away.x*back-away.z*side,own.y,own.z+away.z*back+away.x*side};Hit hit;
        if (!FN(int (*)(V,Hit *,float,int,void *),0xcc54f4)(p,&hit,1.5f,1,0)) continue;
        p=hit.position;
        if (!finite_v(p) || square(p.y-own.y)>2.25f || distance2(p,own)<4.f) continue;
        if (!FN(int (*)(V,V,int,void *,void *),0xcc5310)(own,p,1,path,0)) continue;
        if (FN(int (*)(void *,void *),0xcc5e08)(path,0)!=0) continue;
        if (!have_first) { first=p;have_first=1; }
        V chest=p;chest.y+=1.f;
        V ray={s->enemy.x-chest.x,s->enemy.y+1.f-chest.y,s->enemy.z-chest.z};
        float ray_length=root(square(ray.x)+square(ray.y)+square(ray.z));
        if (!(ray_length>1.f)) continue;
        ray.x/=ray_length;ray.y/=ray_length;ray.z/=ray_length;
        /* Ignore trigger volumes. Shorten ray to avoid counting the enemy itself.
         * Other character colliders can still occlude: this is a cover candidate,
         * not proof that persistent solid-world cover has been found. */
        if (FN(int (*)(V,V,float,int,int,void *),0xcb4488)(chest,ray,ray_length-.75f,-5,1,0)) {
            if (destination(agent,base,p)) { s->destination=p;return 1; }
        }
    }
    if (have_first && destination(agent,base,first)) { s->destination=first;return 1; }
    return 0;
}

/* Called only at original raw-accepted, LookAt-completed kd call. */
__attribute__((visibility("hidden")))
void e2_visible(void *bot,U base,void *target) {
    float now=clock_now(base);State *s=state_for(bot,base,now,1);
    if (!s) { FN(void (*)(void *,void *),0xcca5c4)(bot,0);return; }
    if (!alive(bot)) { clear(s,bot);return; }
    if (!ready(bot)) clear(s,bot);
    if (alive(bot) && target) {
        V seen=position(target,base,0);
        if (finite_v(seen)) { s->enemy=seen;s->seen=now; }
    }
    if (s->phase==SHOOT) FN(void (*)(void *,void *),0xcca5c4)(bot,0);
}

/* Called after original Update, before its unmodified epilogue. */
__attribute__((visibility("hidden")))
void e2_post(void *bot,U base) {
    float now=clock_now(base);State *s=state_for(bot,base,now,0);
    if (!s) return;
    void *agent=FIELD(void *,bot,0xc);
    if (!alive(bot) || !ready(bot) || !agent) { clear(s,bot);return; }
    int ammo=FIELD(int,bot,0x2c);
    if (ammo<s->ammo && FIELD(unsigned char,bot,0x25) && s->phase==SHOOT && now-s->seen<=3.f) {
        if (++s->shots>=2) s->phase=WAIT;
    }
    s->ammo=ammo;
    if (FN(int (*)(void *,void *),0xcc5804)(agent,0)) { clear(s,bot);return; }
    if (s->phase==MOVE) {
        if (FIELD(unsigned char,bot,0x25)) { clear(s,bot);return; }
        V own=position(bot,base,1);
        if (now<s->until && distance2(own,s->destination)>.49f) {
            locomotion(bot,base,1,s->destination);return;
        }
        s->phase=SHOOT;s->shots=0;
    }
    if (s->phase==WAIT) {
        if (now-s->seen>3.f) { clear(s,bot);return; }
        if (FIELD(unsigned char,bot,0x24) && now-s->seen<=.25f)
            locomotion(bot,base,0,s->destination);
        if (FIELD(unsigned char,bot,0x25) || now<s->next_attempt) return;
        if (FN(int (*)(void *,void *),0xcc58a4)(agent,0)) return;
        s->next_attempt=now+4.f;
        V own=position(bot,base,1);
        if (finite_v(own) && choose(s,bot,base,own)) {
            s->phase=MOVE;s->until=now+2.5f;
            locomotion(bot,base,1,s->destination);return;
        }
        /* No accepted route: original combat resumes, no repeated frame search. */
        s->phase=SHOOT;s->shots=0;
    }
    if (s->phase==SHOOT && FIELD(unsigned char,bot,0x24) && now-s->seen<=.25f)
        locomotion(bot,base,0,s->destination);
}

/* A newly started/reused component cannot inherit an earlier instance's phase. */
__attribute__((visibility("hidden")))
void e2_start(void *bot,U base) {
    State *s=state_for(bot,base,clock_now(base),0);
    if (s) s->id=0;
}
