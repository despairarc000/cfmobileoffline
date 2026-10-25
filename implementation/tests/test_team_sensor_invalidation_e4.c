/* Native host contract: explicit owner invalidation is not a game callback. */
#include "../native/team_sensor_freshness_e4.h"
#include <assert.h>
#include <stdio.h>
#include <stdint.h>

static CFTeamScan accepted(uint32_t epoch, uint32_t seq, uint32_t id, float at) {
    CFTeamScan s = {0};
    s.epoch = epoch;
    s.sequence = seq;
    s.target_id = id;
    s.sampled_at = at;
    s.scanned_candidates = 1;
    s.accepted_this_scan = 1;
    s.target_alive = 1;
    s.se = 1;
    s.x = 4.0f;
    return s;
}

static CFTeamTarget query(const CFTeamSensor *state, float now) {
    return cf_team_sensor_query(state, now, 0.45f, 2.0f);
}

int main(void) {
    CFTeamSensor a = {0}, b = {0};
    CFTeamScan s = accepted(21, 1, 77, 1.0f);
    assert(!cf_team_sensor_invalidate(&a, 21, 1, 77)); /* no epoch/sample */
    cf_team_sensor_reset(&a, 21);
    assert(!cf_team_sensor_invalidate(&a, 21, 1, 77)); /* no memory */
    assert(cf_team_sensor_ingest(&a, &s));
    assert(query(&a, 1.1f).kind == CF_TEAM_VISIBLE_SNAPSHOT);

    /* Failed scan is not proof of target death; preserve last-known memory. */
    s = accepted(21, 2, 77, 1.2f);
    s.accepted_this_scan = 0;
    s.target_alive = 0;
    assert(cf_team_sensor_ingest(&a, &s));
    assert(query(&a, 1.2f).kind == CF_TEAM_LAST_KNOWN);
    assert(!cf_team_sensor_invalidate(NULL, 21, 2, 77));
    assert(!cf_team_sensor_invalidate(&a, 0, 2, 77));
    assert(!cf_team_sensor_invalidate(&a, 20, 2, 77));
    assert(!cf_team_sensor_invalidate(&a, 21, 2, 77)); /* failed scan is not acceptance */
    assert(a.accepted_sequence == 1 && a.last_sequence == 2);
    assert(!cf_team_sensor_invalidate(&a, 21, 2, 0));
    assert(!cf_team_sensor_invalidate(&a, 21, 2, 88)); /* wrong target */
    assert(query(&a, 1.2f).kind == CF_TEAM_LAST_KNOWN);

    /* Owner-confirmed invalidation removes only the matching memory. */
    assert(cf_team_sensor_invalidate(&a, 21, 1, 77));
    assert(query(&a, 1.2f).kind == CF_TEAM_NO_TARGET);
    assert(a.last_sequence == 2 && a.have_sample);
    assert(a.accepted_sequence == 0);
    assert(a.target_id == 0 && !a.have_memory && !a.visible_at_sample);
    assert(a.x == 0.0f && a.y == 0.0f && a.z == 0.0f);
    assert(!cf_team_sensor_invalidate(&a, 21, 1, 77)); /* idempotent refusal */
    s = accepted(21, 2, 77, 1.3f);
    assert(!cf_team_sensor_ingest(&a, &s)); /* cannot replay old scan */

    /* Reacquisition is allowed only via a new accepted scan. */
    s = accepted(21, 3, 88, 1.4f);
    assert(cf_team_sensor_ingest(&a, &s));
    assert(query(&a, 1.4f).target_id == 88);
    assert(!cf_team_sensor_invalidate(&a, 21, 2, 77)); /* stale callback */
    assert(!cf_team_sensor_invalidate(&a, 21, 3, 77)); /* different target */
    assert(!cf_team_sensor_invalidate(&a, 21, 2, 88)); /* wrong sequence */
    assert(query(&a, 1.4f).kind == CF_TEAM_VISIBLE_SNAPSHOT);

    /* Misses preserve the last accepted token, not the latest scan sequence. */
    s = accepted(21, 4, 88, 1.5f);
    s.scanned_candidates = 0;
    assert(cf_team_sensor_ingest(&a, &s));
    assert(a.last_sequence == 4 && a.accepted_sequence == 3);
    assert(!cf_team_sensor_invalidate(&a, 21, 4, 88));
    assert(query(&a, 1.5f).kind == CF_TEAM_LAST_KNOWN);

    /* Reaccepting the SAME ID invalidates the earlier callback token. */
    s = accepted(21, 5, 88, 1.6f);
    assert(cf_team_sensor_ingest(&a, &s));
    assert(a.accepted_sequence == 5);
    assert(!cf_team_sensor_invalidate(&a, 21, 3, 88));
    assert(query(&a, 1.6f).kind == CF_TEAM_VISIBLE_SNAPSHOT);
    assert(cf_team_sensor_invalidate(&a, 21, 5, 88));
    assert(query(&a, 1.6f).kind == CF_TEAM_NO_TARGET);

    /* Independent bot state, generation reset and no cross-owner clearing. */
    cf_team_sensor_reset(&b, 22);
    s = accepted(22, 1, 88, 1.4f);
    assert(cf_team_sensor_ingest(&b, &s));
    cf_team_sensor_reset(&a, 23);
    assert(!cf_team_sensor_invalidate(&a, 21, 3, 88));
    assert(!cf_team_sensor_invalidate(&a, 23, 3, 88));
    assert(query(&a, 1.4f).kind == CF_TEAM_NO_TARGET);
    assert(query(&b, 1.4f).kind == CF_TEAM_VISIBLE_SNAPSHOT);
    assert(cf_team_sensor_invalidate(&b, 22, 1, 88));
    assert(query(&b, 1.4f).kind == CF_TEAM_NO_TARGET);

    /* Serial rollover: accepted token UINT32_MAX survives failed scan 0. */
    cf_team_sensor_reset(&b, 24);
    s = accepted(24, UINT32_MAX, 66, 2.0f);
    assert(cf_team_sensor_ingest(&b, &s));
    s = accepted(24, 0, 66, 2.1f);
    s.accepted_this_scan = 0;
    assert(cf_team_sensor_ingest(&b, &s));
    assert(b.last_sequence == 0 && b.accepted_sequence == UINT32_MAX);
    assert(!cf_team_sensor_invalidate(&b, 24, 0, 66));
    assert(cf_team_sensor_invalidate(&b, 24, UINT32_MAX, 66));
    assert(!cf_team_sensor_ingest(&b, &s)); /* replay still rejected */

    puts("E4 explicit target invalidation: PASS (host contract only)");
    return 0;
}
