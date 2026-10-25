#ifndef CF_TEAM_SENSOR_FRESHNESS_E4_H
#define CF_TEAM_SENSOR_FRESHNESS_E4_H

/* Host-verifiable, allocation-free native policy component. NOT an IL2CPP hook. */
#include <stdint.h>

typedef struct {
    uint32_t epoch;               /* Per-match/per-bot generation; nonzero. */
    uint32_t sequence;            /* Incremented on each COMPLETED fdis scan. */
    uint32_t scanned_candidates;  /* Count from the fresh scan, not cached flags. */
    uint32_t target_id;           /* Stable identity for this epoch; zero = none. */
    uint8_t se;                   /* Fresh bot visibility result. */
    uint8_t pl;                   /* Fresh player visibility result. */
    uint8_t accepted_this_scan;   /* Must come from the current cha acceptance path. */
    uint8_t target_alive;         /* Checked at the scan, not assumed later. */
    float sampled_at;            /* Monotonic Unity-scaled time for the scan. */
    float x, y, z;                /* Captured ONLY when the scan accepts target. */
} CFTeamScan;

typedef struct {
    uint32_t epoch;
    uint32_t last_sequence;
    uint32_t target_id;
    uint8_t have_sample;
    uint8_t visible_at_sample;
    uint8_t have_memory;
    uint8_t reserved;
    float last_sample_at;
    float last_seen_at;
    float x, y, z;
} CFTeamSensor;

typedef enum {
    CF_TEAM_NO_TARGET = 0,
    CF_TEAM_VISIBLE_SNAPSHOT = 1,
    CF_TEAM_LAST_KNOWN = 2
} CFTeamTargetKind;

typedef struct {
    CFTeamTargetKind kind;
    uint32_t target_id;
    float x, y, z;
} CFTeamTarget;

/* Explicitly reset on spawn, replacement, mode exit or new match. */
void cf_team_sensor_reset(CFTeamSensor *state, uint32_t epoch);

/* Returns 1 for a consumed completed scan, 0 for invalid/replayed/out-of-order input.
   A consumed empty/failed scan clears current visibility, but may retain old position.
   Does NOT invoke Unity, read managed pointers, raycast or update the original fdis. */
int cf_team_sensor_ingest(CFTeamSensor *state, const CFTeamScan *scan);

/* Explicit owner-confirmed target death/despawn/cancel, NOT inferred from a
   failed scan or a cached fdis flag. The caller must supply the current
   generation, completed-scan sequence and target identity. A stale callback
   must not erase a later target. Returns 1 only if memory was invalidated.
   This preserves scan ordering; no Unity/IL2CPP owner callback is mapped yet. */
int cf_team_sensor_invalidate(CFTeamSensor *state, uint32_t epoch,
                              uint32_t expected_sequence, uint32_t target_id);

/* Returns a copied position only. Caller MUST NOT read target's live transform
   after LOS expires. visible_age and memory_age are caller-selected bounds in
   the same time units as sampled_at (e.g. 0.45f and 2.0f). */
CFTeamTarget cf_team_sensor_query(const CFTeamSensor *state, float now,
                                  float visible_age, float memory_age);

#endif
