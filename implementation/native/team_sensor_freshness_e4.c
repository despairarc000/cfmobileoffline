#include "team_sensor_freshness_e4.h"

/* Avoid libm/heap/runtime dependencies for a future ARM32 freestanding build. */
static int valid_float(float x) { return x == x && x > -100000.0f && x < 100000.0f; }
static int valid_position(const CFTeamScan *s) {
    return valid_float(s->x) && valid_float(s->y) && valid_float(s->z);
}

void cf_team_sensor_reset(CFTeamSensor *state, uint32_t epoch) {
    if (!state) return;
    *state = (CFTeamSensor){0};
    state->epoch = epoch;
}

int cf_team_sensor_ingest(CFTeamSensor *state, const CFTeamScan *scan) {
    if (!state || !scan || !state->epoch || scan->epoch != state->epoch ||
        !valid_float(scan->sampled_at) || scan->sampled_at < 0.0f) return 0;

    if (state->have_sample) {
        /* Half-range serial ordering permits wraparound but rejects replay. */
        uint32_t advance = scan->sequence - state->last_sequence;
        if (!advance || advance >= 0x80000000u ||
            scan->sampled_at < state->last_sample_at) return 0;
    }

    state->last_sequence = scan->sequence;
    state->last_sample_at = scan->sampled_at;
    state->have_sample = 1;
    state->visible_at_sample = 0;

    /* Cached fdis.se/pl/sde are NOT fresh evidence. The caller must supply
       the current completed scan's acceptance event and a nonempty scan. */
    if (!scan->scanned_candidates || !scan->accepted_this_scan ||
        !scan->target_alive || !scan->target_id ||
        (!!scan->se == !!scan->pl) || !valid_position(scan)) return 1;

    state->visible_at_sample = 1;
    state->have_memory = 1;
    state->target_id = scan->target_id;
    state->accepted_sequence = scan->sequence;
    state->last_seen_at = scan->sampled_at;
    state->x = scan->x;
    state->y = scan->y;
    state->z = scan->z;
    return 1;
}

int cf_team_sensor_invalidate(CFTeamSensor *state, uint32_t epoch,
                              uint32_t expected_accepted_sequence, uint32_t target_id) {
    if (!state || !state->epoch || epoch != state->epoch ||
        !state->have_sample || !state->have_memory || !target_id ||
        target_id != state->target_id ||
        expected_accepted_sequence != state->accepted_sequence) return 0;

    /* Keep completed-scan ordering; clear only the accepted target token. */
    state->accepted_sequence = 0;
    state->have_memory = 0;
    state->visible_at_sample = 0;
    state->target_id = 0;
    state->last_seen_at = 0.0f;
    state->x = state->y = state->z = 0.0f;
    return 1;
}

CFTeamTarget cf_team_sensor_query(const CFTeamSensor *state, float now,
                                  float visible_age, float memory_age) {
    CFTeamTarget out = {0};
    if (!state || !state->epoch || !state->have_memory ||
        !valid_float(now) || !valid_float(visible_age) ||
        !valid_float(memory_age) || visible_age <= 0.0f ||
        memory_age <= 0.0f || now < state->last_seen_at ||
        now < state->last_sample_at) return out;

    float elapsed = now - state->last_seen_at;
    if (elapsed > memory_age) return out;

    out.target_id = state->target_id;
    out.x = state->x;
    out.y = state->y;
    out.z = state->z;
    out.kind = (state->visible_at_sample &&
                now - state->last_sample_at <= visible_age)
                   ? CF_TEAM_VISIBLE_SNAPSHOT : CF_TEAM_LAST_KNOWN;
    return out;
}
