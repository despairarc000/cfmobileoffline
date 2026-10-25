#include "../native/team_sensor_freshness_e4.h"
#include <assert.h>
#include <stdint.h>
#include <stdio.h>

static CFTeamScan sample(uint32_t epoch, uint32_t seq, float at) {
    CFTeamScan s = {0};
    s.epoch=epoch; s.sequence=seq; s.sampled_at=at;
    s.scanned_candidates=2; s.target_id=77;
    s.se=1; s.accepted_this_scan=1; s.target_alive=1;
    s.x=10.0f; s.y=2.0f; s.z=3.0f;
    return s;
}
static CFTeamTarget query(CFTeamSensor *s,float now) {
    return cf_team_sensor_query(s,now,0.45f,2.0f);
}
int main(void) {
    CFTeamSensor a={0}, b={0};
    CFTeamScan s=sample(12,1,1.0f);
    assert(!cf_team_sensor_ingest(&a,&s)); /* explicit generation required */
    cf_team_sensor_reset(&a,12);
    assert(cf_team_sensor_ingest(&a,&s));
    assert(query(&a,1.2f).kind==CF_TEAM_VISIBLE_SNAPSHOT);
    assert(query(&a,1.2f).x==10.0f);
    assert(query(&a,1.5f).kind==CF_TEAM_LAST_KNOWN); /* no live read */
    assert(query(&a,3.01f).kind==CF_TEAM_NO_TARGET); /* expires */

    /* Replayed/out-of-order scans cannot revive a lost target. */
    s=sample(12,1,1.2f); assert(!cf_team_sensor_ingest(&a,&s));
    s=sample(12,0,1.2f); assert(!cf_team_sensor_ingest(&a,&s));
    s=sample(11,2,1.2f); assert(!cf_team_sensor_ingest(&a,&s));

    /* Original fdis empty-array path retains se/pl/sde: do NOT chase it. */
    s=sample(12,2,1.3f);s.scanned_candidates=0;
    assert(cf_team_sensor_ingest(&a,&s));
    assert(query(&a,1.3f).kind==CF_TEAM_LAST_KNOWN);
    assert(query(&a,1.3f).target_id==77);
    /* Even nonempty cached flags are insufficient without a fresh acceptance. */
    s=sample(12,3,1.5f);s.accepted_this_scan=0;
    assert(cf_team_sensor_ingest(&a,&s));
    assert(query(&a,1.5f).kind==CF_TEAM_LAST_KNOWN);
    /* Both or neither flags, dead target and bad coordinates are rejected. */
    s=sample(12,4,1.7f);s.pl=1;
    assert(cf_team_sensor_ingest(&a,&s));
    assert(query(&a,1.7f).kind==CF_TEAM_LAST_KNOWN);
    s=sample(12,5,1.9f);s.target_alive=0;
    assert(cf_team_sensor_ingest(&a,&s));
    s=sample(12,6,2.0f);s.x=1.0e30f;
    assert(cf_team_sensor_ingest(&a,&s));
    assert(query(&a,2.0f).kind==CF_TEAM_LAST_KNOWN);

    /* Reacquisition replaces only the copied position and target identity. */
    s=sample(12,7,2.2f);s.target_id=88;s.x=25.0f;
    assert(cf_team_sensor_ingest(&a,&s));
    assert(query(&a,2.2f).kind==CF_TEAM_VISIBLE_SNAPSHOT);
    assert(query(&a,2.2f).target_id==88);
    assert(query(&a,2.2f).x==25.0f);
    s=sample(12,8,2.1f);assert(!cf_team_sensor_ingest(&a,&s));
    assert(query(&a,2.2f).target_id==88);
    assert(query(&a,2.0f).kind==CF_TEAM_NO_TARGET); /* clock reversal */

    /* A replacement bot cannot inherit another bot's target memory. */
    cf_team_sensor_reset(&a,13);
    assert(query(&a,2.3f).kind==CF_TEAM_NO_TARGET);
    s=sample(12,9,2.3f);assert(!cf_team_sensor_ingest(&a,&s));
    s=sample(13,1,2.3f);assert(cf_team_sensor_ingest(&a,&s));

    /* Independent bots and half-range serial rollover. */
    cf_team_sensor_reset(&b,22);
    s=sample(22,UINT32_MAX,10.0f);assert(cf_team_sensor_ingest(&b,&s));
    s=sample(22,0,10.2f);s.scanned_candidates=0;
    assert(cf_team_sensor_ingest(&b,&s));
    assert(query(&b,10.2f).kind==CF_TEAM_LAST_KNOWN);
    assert(query(&a,2.3f).target_id==77);
    assert(query(&b,10.2f).target_id==77);
    s=sample(22,UINT32_MAX,10.4f);assert(!cf_team_sensor_ingest(&b,&s));

    /* Reject invalid caller inputs, zero epoch and invalid query bounds. */
    assert(!cf_team_sensor_ingest(NULL,&s));
    assert(!cf_team_sensor_ingest(&a,NULL));
    assert(cf_team_sensor_query(&a,2.3f,0.0f,2.0f).kind==CF_TEAM_NO_TARGET);
    cf_team_sensor_reset(&b,0);
    assert(!cf_team_sensor_ingest(&b,&s));
    puts("E4 sensor freshness native C: PASS (host contract only)");
    return 0;
}
