#ifndef PHASE4_POLICY_H
#define PHASE4_POLICY_H
/* Original standalone fictional-cue host reference. No game or device integration. */
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>

#define PC_ROUTE_CAP 8
#define PC_TRACK_CAP 16
#define PC_MEMORY_CAP 16
#define PC_FAILURE_CAP 32
#define PC_MS_NONE INT64_C(-1)

typedef struct { uint32_t scene, round, slot, birth, epoch; } pc_scope;
typedef struct { uint32_t scene, round, slot, birth; } pc_track;
typedef struct { uint32_t id, surface; } pc_cue;
typedef enum { PC_NONE, PC_SEEN, PC_MISS, PC_UNCHECKED } pc_sight_kind;
typedef enum { PC_IDLE, PC_NOTICE, PC_RESPOND, PC_WATCH, PC_INSPECT, PC_ROAM, PC_RECOVER, PC_OBSERVE } pc_kind;
typedef enum { PC_NO_OWNER, PC_READY, PC_BLOCKED_CLOCK, PC_BLOCKED_GOAL, PC_BLOCKED_URGENT, PC_DEAD, PC_HANDOFF, PC_STOCK } pc_status;
typedef enum { PC_EMPTY, PC_PENDING, PC_RUNNING, PC_DRAINING } pc_phase;
typedef enum { PC_ACK, PC_PROGRESS, PC_DONE, PC_FAILED, PC_RELEASED } pc_receipt_kind;
typedef enum { PC_IGNORED, PC_FUTURE, PC_ACCEPTED, PC_ADVANCED, PC_COMPLETED, PC_FAILURE, PC_OBSOLETE } pc_result;

typedef struct { pc_kind kind; pc_cue cue; } pc_goal;
typedef struct { pc_scope owner; uint64_t serial; } pc_token;
typedef struct {
    pc_sight_kind kind; pc_scope observer; pc_track target; pc_cue cue;
    uint64_t seq; int64_t at;
} pc_sight;
typedef struct {
    int64_t now; pc_sight sight; bool urgent;
    size_t route_count; pc_cue routes[PC_ROUTE_CAP];
} pc_snapshot;
typedef struct {
    pc_token token; pc_goal goal; int64_t at, evidence_at;
    uint64_t encounter;
} pc_offer;
typedef struct {
    pc_token token; pc_receipt_kind kind; int64_t at;
    pc_cue route; uint32_t along_mm; bool empty, quiet;
} pc_receipt;
typedef struct {
    pc_scope owner; uint64_t claim, next_claim, next_serial;
    int64_t now; bool dead, stock;
    pc_phase phase; pc_offer offer; uint64_t lease_claim;
    int64_t progress_at, receipt_at; uint32_t best_mm;
    uint32_t stop_count;
} pc_port;

typedef struct {
    bool used; pc_track who; pc_cue cue;
    int64_t at; uint8_t count;
} pc_memory;
typedef struct { bool used; uint32_t slot, birth; } pc_lifetime;
typedef struct { bool used; pc_cue cue; int64_t inspected_at, completed_at; } pc_visit;
typedef struct { bool used; pc_goal goal; uint8_t failures; int64_t retry_at; } pc_failure;
typedef struct {
    pc_scope scope; uint64_t claim; pc_status status; int64_t now;
    bool live, handoff, urgent, visible, have_last, have_envelope;
    pc_track track, last_track; pc_cue last, watch, rotor;
    int64_t last_at, observed_at, envelope_at, miss_at, episode_at, lost_at, watch_since;
    uint64_t seq, episodes, encounter, response_revision;
    pc_memory memory[PC_MEMORY_CAP];
    pc_lifetime known[PC_TRACK_CAP];
    pc_visit visits[PC_MEMORY_CAP];
    pc_failure failures[PC_FAILURE_CAP];
    pc_goal challenger; bool have_challenger;
    int64_t challenger_first, challenger_last;
} pc_policy;

/* Single serialized trusted adapter, externally stamped lifetimes and independent clock. */
void pc_port_init(pc_port *port, pc_scope owner);
bool pc_port_advance(pc_port *port, int64_t now);
bool pc_port_bind(pc_port *port, pc_scope expected, pc_scope replacement);
pc_result pc_port_receipt(pc_port *port, pc_receipt r);
bool pc_policy_init(pc_policy *policy, pc_port *port, pc_scope scope);
bool pc_policy_tick(pc_policy *policy, pc_port *port, const pc_snapshot *in, pc_offer *out);
pc_result pc_policy_receipt(pc_policy *policy, pc_port *port, pc_receipt r);
bool pc_policy_end(pc_policy *policy, pc_port *port);
bool pc_policy_stock(pc_policy *policy, pc_port *port, bool permitted);
bool pc_reaction_ready(const pc_policy *policy, int64_t now);
pc_cue pc_estimate(const pc_policy *policy, int64_t now);
const char *pc_kind_name(pc_kind kind);
#endif
