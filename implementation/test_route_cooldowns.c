/* Host only. Construct every history via the public ABI, including every
 * successful completion and failure. Never seed or edit the retry table. */
#include "phase4_callable_abi.h"
#include <string.h>

/* The native executable and the independent ARM caller use the same tests.
 * Only the dispatcher and reporting differ. */
#ifdef ROUTE_FREESTANDING
static p4_call_fn dispatch;
static uint32_t *failed_line;
#define CHECK(expr) do { if (!(expr)) { *failed_line=__LINE__; __builtin_trap(); } } while (0)
#else
#include <stdio.h>
#include <stdlib.h>
#define dispatch p4_call_v1
#define CHECK(expr) do { if (!(expr)) { \
    fprintf(stderr, "line %d: %s\n", __LINE__, #expr); exit(1); \
} } while (0)
#endif

enum { RECORD_BYTES=40, MAX_STEPS=20000 };
static uint8_t *trace;
static uint32_t calls, steps;

typedef struct {
    pc_port port;
    pc_policy policy;
    pco_bridge bridge;
    uint64_t seq;
    int64_t now;
} fixture;

static const pc_scope self = {1, 1, 5, 1, 1};
static const pc_track target = {1, 1, 9, 1};
static bool baseline;

static p4_request request(fixture *f, p4_operation op) {
    return (p4_request){
        .version=P4_ABI_VERSION, .size=sizeof(p4_request), .operation=op,
        .port=&f->port, .port_bytes=sizeof f->port,
        .policy=&f->policy, .policy_bytes=sizeof f->policy,
        .bridge=&f->bridge, .bridge_bytes=sizeof f->bridge,
        .scope=self, .target=target
    };
}

static p4_response call(p4_request q) {
    p4_response r;
    CHECK(dispatch(&q, &r) == P4_OK);
    CHECK(r.version==P4_ABI_VERSION && r.size==sizeof r);
    ++calls;
    return r;
}

static void start(fixture *f) {
    memset(f, 0, sizeof *f);
    CHECK(call(request(f, P4_PORT_INIT)).value == 1);
    CHECK(call(request(f, P4_POLICY_INIT)).value == 1);
    CHECK(call(request(f, P4_BRIDGE_INIT)).value == 1);
    CHECK(call(request(f, P4_TARGET_BIND)).value == 1);
}

static void put32(uint8_t *p, uint32_t n) {
    for (unsigned i=0; i<4; ++i) p[i]=(uint8_t)(n >> (8*i));
}

static void put64(uint8_t *p, uint64_t n) {
    put32(p, (uint32_t)n);
    put32(p+4, (uint32_t)(n >> 32));
}

/* Compare logical decisions, never native struct padding or pointers. */
static void record_step(int64_t now, const pco_step_result *r) {
    CHECK(steps<MAX_STEPS && now>=0 && now<=UINT32_MAX);
    const pc_offer *o=&r->offer;
    if (r->offered) {
        pc_scope s=o->token.owner;
        CHECK(s.scene==self.scene && s.round==self.round && s.slot==self.slot &&
              s.birth==self.birth && s.epoch==self.epoch);
        CHECK(o->at==now && o->token.serial!=0);
    }
    if (trace) {
        uint8_t *p=trace+steps*RECORD_BYTES;
        put32(p, (uint32_t)now);
        put32(p+4, r->offered ? (uint32_t)o->goal.kind : UINT32_MAX);
        put32(p+8, r->offered ? o->goal.cue.id : 0);
        put32(p+12, r->offered ? o->goal.cue.surface : 0);
        put64(p+16, r->offered ? o->token.serial : 0);
        put64(p+24, r->offered ? (uint64_t)o->evidence_at : 0);
        put64(p+32, r->offered ? o->encounter : 0);
    }
    ++steps;
}

/* A fresh, complete, single-route grant independent of the scan. */
static pco_step_result step(fixture *f, int64_t now, pc_cue cue, pco_kind scan, bool urgent) {
    uint8_t w[PCO_WIRE_BYTES]={0};
    put32(w, PCO_MAGIC);
    w[4]=PCO_VERSION;
    w[6]=PCO_WIRE_BYTES;
    put32(w+8, scan);
    put32(w+16, self.scene);
    put32(w+20, self.round);
    put32(w+24, self.slot);
    put32(w+28, self.birth);
    put32(w+32, self.epoch);
    put64(w+40, ++f->seq);
    put64(w+48, now);
    put64(w+56, scan==PCO_UNKNOWN ? UINT64_MAX : (uint64_t)now);
    put64(w+64, now);
    pco_result expected=PCO_NO_UPDATE;
    if (scan==PCO_ACCEPTED || scan==PCO_NO_MATCH) {
        put32(w+12, scan==PCO_ACCEPTED ? PCO_POS_FLAGS : PCO_NEG_FLAGS);
        put32(w+72, target.scene);
        put32(w+76, target.round);
        put32(w+80, target.slot);
        put32(w+84, target.birth);
        expected=scan==PCO_ACCEPTED ? PCO_POS_UPDATE : PCO_NEG_UPDATE;
        if (scan==PCO_ACCEPTED) {
            put32(w+88, cue.id);
            put32(w+92, cue.surface);
        }
    }
    pco_route_view route={.version=PCO_VERSION, .owner=self, .revision=f->seq,
        .observed_at=now, .complete=true, .count=1, .cues={cue}};
    p4_request q=request(f, P4_STEP);
    q.now=f->now=now;
    q.flags=urgent;
    q.wire=w;
    q.wire_bytes=sizeof w;
    q.routes=&route;
    q.route_bytes=sizeof route;
    pco_step_result r=call(q).step;
    CHECK(r.routes_valid && r.observation==expected);
    record_step(now, &r);
    if (r.offered && (r.offer.goal.kind==PC_ROAM || r.offer.goal.kind==PC_INSPECT)) {
        CHECK(r.offer.goal.cue.id==cue.id && r.offer.goal.cue.surface==cue.surface);
    }
    return r;
}

static pc_result send_receipt(fixture *f, pc_offer o, pc_receipt_kind kind, bool quiet) {
    p4_request q=request(f, P4_POLICY_RECEIPT);
    q.receipt=(pc_receipt){.token=o.token, .kind=kind, .at=f->now,
        .quiet=quiet, .route=o.goal.cue, .empty=o.goal.kind==PC_INSPECT};
    return (pc_result)call(q).value;
}

static pc_kind finish(fixture *f, pco_step_result r, bool fail) {
    CHECK(r.offered);
    CHECK(send_receipt(f,r.offer,PC_ACK,false)==PC_ACCEPTED);
    CHECK(send_receipt(f,r.offer,fail ? PC_FAILED : PC_DONE,true)==
          (fail ? PC_FAILURE : PC_COMPLETED));
    return r.offer.goal.kind;
}

static pc_kind travel(fixture *f, int64_t now, uint32_t id, bool fail) {
    return finish(f,step(f,now,(pc_cue){id,1},PCO_UNKNOWN,false),fail);
}

static void long_session(void) {
    fixture f;
    start(&f);
    unsigned moved=0;
    for (unsigned i=1; i<=256; ++i) {
        pc_kind action=travel(&f,1000*i,i,false);
        CHECK(action==(baseline && i>PC_FAILURE_CAP ? PC_OBSERVE : PC_ROAM));
        moved += action==PC_ROAM;
    }
    pc_cue next={257,1};
    pc_kind first=finish(&f,step(&f,257000,next,PCO_ACCEPTED,false),false);
    pc_kind second=finish(&f,step(&f,257220,next,PCO_ACCEPTED,false),false);
    CHECK(first==(baseline ? PC_OBSERVE : PC_NOTICE));
    CHECK(second==(baseline ? PC_OBSERVE : PC_RESPOND));
    pco_step_result urgent=step(&f,258000,next,PCO_UNKNOWN,true);
    if (baseline) CHECK(!urgent.offered);
    else CHECK(finish(&f,urgent,false)==PC_RECOVER);
    CHECK(moved==(baseline ? PC_FAILURE_CAP : 256));
#ifndef ROUTE_FREESTANDING
    if (!trace) printf("roam=%u/256 sight=%s,%s urgent=%s\n", moved,pc_kind_name(first),
                       pc_kind_name(second),urgent.offered ? pc_kind_name(urgent.offer.goal.kind) : "none");
#endif
}

static void deadlines(void) {
    fixture f;
    start(&f);
    for (unsigned i=0; i<PC_FAILURE_CAP; ++i)
        CHECK(travel(&f,10*i,i+1,false)==PC_ROAM);
    CHECK(travel(&f,599,90,false)==PC_OBSERVE);
    CHECK(travel(&f,600,90,false)==(baseline ? PC_OBSERVE : PC_ROAM));
    CHECK(travel(&f,609,2,false)==PC_OBSERVE);
    CHECK(travel(&f,610,2,false)==PC_ROAM);

    start(&f);
    CHECK(travel(&f,0,1,false)==PC_ROAM);
    CHECK(finish(&f,step(&f,1,(pc_cue){1,2},PCO_UNKNOWN,false),false)==PC_ROAM);
    CHECK(travel(&f,599,1,false)==PC_OBSERVE);
    CHECK(travel(&f,600,1,false)==PC_ROAM);
}

/* One failed attempt must survive a later success on that same route.
 * Once all slots have real failures, unknown routes must still be declined. */
static void failures(void) {
    fixture f;
    start(&f);
    CHECK(travel(&f,0,1,true)==PC_ROAM);
    CHECK(travel(&f,399,1,false)==PC_OBSERVE);
    CHECK(travel(&f,400,1,false)==PC_ROAM);
    CHECK(travel(&f,999,1,false)==PC_OBSERVE);
    CHECK(travel(&f,1000,1,true)==PC_ROAM);
    CHECK(travel(&f,5000,1,false)==PC_OBSERVE);
    for (unsigned i=2; i<=PC_FAILURE_CAP; ++i)
        CHECK(travel(&f,5000+1000*i,i,true)==PC_ROAM);
    CHECK(travel(&f,100000,99,false)==PC_OBSERVE);
    CHECK(travel(&f,100001,2,true)==PC_ROAM);
    CHECK(travel(&f,200000,2,false)==PC_OBSERVE);
    CHECK(travel(&f,200001,1,false)==PC_OBSERVE);
}

static void inspection(void) {
    fixture f;
    start(&f);
    for (unsigned i=1; i<PC_FAILURE_CAP; ++i)
        CHECK(travel(&f,1000*i,i,true)==PC_ROAM);
    pc_cue clue={70,1};
    CHECK(finish(&f,step(&f,40000,clue,PCO_ACCEPTED,false),false)==PC_NOTICE);
    CHECK(finish(&f,step(&f,40001,clue,PCO_NO_MATCH,false),false)==PC_WATCH);
    CHECK(finish(&f,step(&f,40601,clue,PCO_UNKNOWN,false),false)==PC_INSPECT);
    CHECK(travel(&f,41200,90,false)==PC_OBSERVE);
    CHECK(travel(&f,41201,90,false)==(baseline ? PC_OBSERVE : PC_ROAM));
    CHECK(travel(&f,43000,1,true)==PC_ROAM);
    CHECK(travel(&f,44000,1,false)==PC_OBSERVE);
}

static void release_required(void) {
    fixture f;
    start(&f);
    pco_step_result r=step(&f,0,(pc_cue){1,1},PCO_UNKNOWN,false);
    CHECK(r.offered && r.offer.goal.kind==PC_ROAM);
    CHECK(send_receipt(&f,r.offer,PC_ACK,false)==PC_ACCEPTED);
    CHECK(send_receipt(&f,r.offer,PC_DONE,false)==PC_COMPLETED);
    CHECK(!step(&f,600,(pc_cue){2,1},PCO_UNKNOWN,false).offered);
    CHECK(!step(&f,6000,(pc_cue){2,1},PCO_UNKNOWN,true).offered);
    CHECK(send_receipt(&f,r.offer,PC_RELEASED,true)==PC_OBSOLETE);
    CHECK(travel(&f,6001,2,false)==PC_ROAM);
}

/* With a new destination on every step, each of the 32 slots can admit one
 * completion per 600 ms. A full burst must wait until the first slot expires. */
static void bursts(void) {
    static const unsigned spacing[]={1,10,18,19,20,100,599,600,601};
    for (size_t n=0; n<sizeof spacing/sizeof spacing[0]; ++n) {
        fixture f;
        start(&f);
        unsigned period=(600+spacing[n]-1)/spacing[n];
        for (unsigned i=0; i<2048; ++i) {
            bool space=(baseline ? i : i%period)<PC_FAILURE_CAP;
            CHECK(travel(&f,i*spacing[n],i+1,false)==(space ? PC_ROAM : PC_OBSERVE));
        }
    }
}

/* The actor stays alive. Even the same surface can be issued again, so only
 * the offer serial separates a stale receipt from a current one. */
static void reject_old_receipts(fixture *f, pc_offer old) {
    static const pc_receipt_kind kinds[]={PC_ACK,PC_PROGRESS,PC_DONE,PC_FAILED,PC_RELEASED};
    for (unsigned port_only=0; port_only<2; ++port_only) {
        for (size_t i=0; i<sizeof kinds/sizeof kinds[0]; ++i) {
            p4_request q=request(f,port_only ? P4_PORT_RECEIPT : P4_POLICY_RECEIPT);
            q.receipt=(pc_receipt){.token=old.token, .kind=kinds[i], .at=f->now,
                .route=old.goal.cue, .along_mm=100, .quiet=true};
            CHECK(call(q).value==PC_IGNORED);
        }
    }
}

static void late_route(bool same_destination) {
    fixture f;
    start(&f);
    pc_cue initial={41,1}, next={same_destination ? 41u : 42u,1};
    pco_step_result old=step(&f,0,initial,PCO_UNKNOWN,false);
    CHECK(old.offered && old.offer.goal.kind==PC_ROAM);
    CHECK(send_receipt(&f,old.offer,PC_ACK,false)==PC_ACCEPTED);
    CHECK(send_receipt(&f,old.offer,PC_DONE,false)==PC_COMPLETED);
    CHECK(!step(&f,600,next,PCO_UNKNOWN,false).offered);
    CHECK(send_receipt(&f,old.offer,PC_RELEASED,true)==PC_OBSOLETE);

    pco_step_result now=step(&f,601,next,PCO_UNKNOWN,false);
    CHECK(now.offered && now.offer.goal.kind==PC_ROAM);
    CHECK(old.offer.token.serial!=now.offer.token.serial);
    reject_old_receipts(&f,old.offer);
    CHECK(send_receipt(&f,now.offer,PC_ACK,false)==PC_ACCEPTED);
    CHECK(!step(&f,650,next,PCO_UNKNOWN,false).offered);
    reject_old_receipts(&f,old.offer);
    p4_request progress=request(&f,P4_POLICY_RECEIPT);
    progress.receipt=(pc_receipt){.token=now.offer.token, .kind=PC_PROGRESS,
        .at=f.now, .route=next, .along_mm=100};
    CHECK(call(progress).value==PC_ADVANCED);
    CHECK(send_receipt(&f,now.offer,PC_DONE,false)==PC_COMPLETED);
    reject_old_receipts(&f,old.offer);
    CHECK(send_receipt(&f,now.offer,PC_RELEASED,true)==PC_OBSOLETE);
    CHECK(travel(&f,1250,next.id,false)==PC_ROAM);
}

static void suite(void) {
    calls=steps=0;
    long_session();
    deadlines();
    failures();
    inspection();
    release_required();
    bursts();
    late_route(true);
    late_route(false);
}

#ifdef ROUTE_FREESTANDING
/* Result header is four little-endian words, followed by the decisions. */
uint32_t route_entry(p4_call_fn fn, uint32_t *out, uint32_t old, uint32_t bytes) {
    if (bytes<16+RECORD_BYTES*MAX_STEPS) return 1;
    dispatch=fn;
    baseline=old!=0;
    failed_line=out;
    *failed_line=0;
    trace=(uint8_t *)(out+4);
    suite();
    out[1]=calls;
    out[2]=steps;
    out[3]=RECORD_BYTES;
    return 0;
}
#else
int main(int argc, char **argv) {
    baseline=argc>1 && !strcmp(argv[1],"--baseline");
    int arg=baseline ? 2 : 1;
    if (argc==arg+1 && !strcmp(argv[arg],"--trace")) {
        trace=malloc(MAX_STEPS*RECORD_BYTES);
        CHECK(trace!=NULL);
    } else CHECK(argc==arg);
    suite();
    if (trace) {
        uint8_t header[16]={0};
        put32(header+4,calls);
        put32(header+8,steps);
        put32(header+12,RECORD_BYTES);
        CHECK(fwrite(header,1,sizeof header,stdout)==sizeof header);
        CHECK(fwrite(trace,RECORD_BYTES,steps,stdout)==steps);
        free(trace);
    } else puts("PASS route history, cooldowns, failure budgets, inspection, release, bursts and late receipts");
    return 0;
}
#endif
