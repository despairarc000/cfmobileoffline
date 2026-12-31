#ifndef PHASE4_OBSERVATION_BRIDGE_H
#define PHASE4_OBSERVATION_BRIDGE_H
#include "phase4_policy.h"

/* Canonical little-endian wire; never cast input bytes to a native struct.
 * Offsets: magic 0, version 4 (u16), size 6 (u16), kind 8, flags 12,
 * observer scene/round/slot/birth/epoch 16..32, reserved 36,
 * scan sequence 40 (u64), scan start 48, query origin 56, delivery 64 (u64),
 * target scene/round/slot/birth 72..84, cue/surface 88..92,
 * positive-only visible quantized millimeter sample 96..104 (signed i32),
 * reserved 108. No raw pointers. Negative/unknown origin uses UINT64_MAX
 * except exact actual queried-negative, which carries its real origin. */
#define PCO_WIRE_BYTES 112u
#define PCO_VERSION 1u
#define PCO_MAGIC UINT32_C(0x314f4350)
#define PCO_POS_BOUND_MM INT32_C(10000000)
#define PCO_OBS_TTL_MS 250
#define PCO_ROUTE_TTL_MS 500
#define PCO_COMPLETE 1u
#define PCO_RAY 2u
#define PCO_EXACT_LIFE 4u
#define PCO_ORIGIN 8u
#define PCO_POSITIVE 16u
#define PCO_CUE 32u
#define PCO_POS_FLAGS (PCO_COMPLETE|PCO_RAY|PCO_EXACT_LIFE|PCO_ORIGIN|PCO_POSITIVE|PCO_CUE)
#define PCO_NEG_FLAGS (PCO_COMPLETE|PCO_RAY|PCO_EXACT_LIFE|PCO_ORIGIN)

typedef enum { PCO_UNKNOWN=0, PCO_EMPTY=1, PCO_NO_MATCH=2, PCO_ACCEPTED=3, PCO_EPHEMERAL=4, PCO_PARTIAL=5 } pco_kind;
typedef enum { PCO_BAD, PCO_DUPLICATE_OR_LATE, PCO_NO_UPDATE, PCO_POS_UPDATE, PCO_NEG_UPDATE } pco_result;
typedef struct { bool used, live; pc_track life; } pco_target;
typedef struct {
    uint32_t version;
    pc_scope owner;
    uint64_t revision;
    int64_t observed_at;
    bool complete;
    size_t count;
    pc_cue cues[PC_ROUTE_CAP];
} pco_route_view;
typedef struct {
    pc_scope owner;
    uint64_t claim, last_seq;
    int64_t last_delivery, last_origin;
    bool have_scan, have_routes;
    pco_target targets[PC_TRACK_CAP];
    pco_route_view last_routes;
} pco_bridge;
typedef struct {
    pco_result observation;
    bool routes_valid, offered;
    pc_offer offer;
} pco_step_result;
/* Trusted adapter supplies exact scoped lifecycle witnesses and monotone dispatch time.
 * Retain one bridge instance for the policy claimant; do not reinitialize to erase history.
 * The independent port remains live after controller death; receipt ingress is unchanged.
 */
bool pco_bridge_init(pco_bridge *bridge,const pc_policy *policy,const pc_port *port);
bool pco_target_bind(pco_bridge *bridge,pc_track target);
bool pco_target_retire(pco_bridge *bridge,pc_track target);
/* Valid no-update events advance policy time without a sight-refresh. Malformed/replayed
 * envelopes do not call the policy and cannot issue a new offer. Route evidence is optional
 * and independent: invalid/missing/stale route grants yield zero routes, not old cached grants.
 */
pco_step_result pco_step(pco_bridge *bridge,pc_policy *policy,pc_port *port,
                         const uint8_t *record,size_t length,int64_t trusted_now,
                         const pco_route_view *routes,bool urgent);
#endif
