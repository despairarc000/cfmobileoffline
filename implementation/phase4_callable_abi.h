#ifndef PHASE4_CALLABLE_ABI_H
#define PHASE4_CALLABLE_ABI_H
#include "phase4_observation_bridge.h"

/* Ordinary in-process C ABI, not a wire record. Caller storage belongs to one
 * serialized trusted adapter. No game pointer, process access or engine call. */
#define P4_ABI_VERSION 1u
#define P4_LAYOUT_WORDS 18u
typedef enum {
    P4_LAYOUT=0,P4_PORT_INIT,P4_PORT_ADVANCE,P4_PORT_BIND,P4_POLICY_INIT,P4_BRIDGE_INIT,
    P4_TARGET_BIND,P4_TARGET_RETIRE,P4_STEP,P4_PORT_RECEIPT,P4_POLICY_RECEIPT,P4_END,
    P4_STOCK,P4_ESTIMATE,P4_REACTION
} p4_operation;
typedef enum {P4_INVALID=0,P4_OK=1} p4_status;
typedef struct {
    uint32_t version,size,operation,flags; /* flag bit 0 used only for STEP urgent or STOCK permit */
    pc_port *port; uint32_t port_bytes;
    pc_policy *policy; uint32_t policy_bytes;
    pco_bridge *bridge; uint32_t bridge_bytes;
    const uint8_t *wire; uint32_t wire_bytes;
    const pco_route_view *routes; uint32_t route_bytes;
    int64_t now;
    pc_scope scope,replacement;
    pc_track target;
    pc_receipt receipt;
} p4_request;
typedef struct {
    uint32_t version,size,value;
    pc_cue cue;
    pco_step_result step;
    uint32_t layout[P4_LAYOUT_WORDS]; /* size/align pairs, then wire bytes and ABI version */
} p4_response;
typedef uint32_t (*p4_call_fn)(const p4_request *,p4_response *);
/* Caller must provide valid, aligned, nonoverlapping memory objects of the
 * reported sizes. Initial port, policy and bridge storage must be freshly zeroed; function is synchronous and never owns buffers or allocates.
 * A correct size cannot authenticate a pointer or actual lifecycle witness. */
uint32_t p4_call_v1(const p4_request *request,p4_response *response);
#endif
