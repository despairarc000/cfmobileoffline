#define main previous_suite_main
#include "ownership_fixture.c"
#undef main
int main(void){
    const pc_scope oldscope={2,3,4,5,6},newscope={2,3,4,6,7};
    for(unsigned dead=0;dead<2;++dead){
        actor old;prep(&old,oldscope,2);
        pc_offer prev=old.p.offer;
        p4_request q=pair(P4_END,&old,&old);
        if(dead)expect(run(&q).value==1);
        q=req(P4_PORT_BIND);q.port=&old.p;q.port_bytes=sizeof old.p;q.scope=oldscope;q.replacement=newscope;
        expect(run(&q).value==1);
        pc_policy previous=old.b;pco_bridge oldbridge=old.h;
        memset(&old.b,0,sizeof old.b);memset(&old.h,0,sizeof old.h);
        q=pair(P4_POLICY_INIT,&old,&old);q.scope=newscope;expect(run(&q).value==1);
        q=pair(P4_BRIDGE_INIT,&old,&old);q.bridge=&old.h;q.bridge_bytes=sizeof old.h;expect(run(&q).value==1);
        pc_receipt delayed={.kind=PC_RELEASED,.token=prev.token,.at=20,.quiet=true};
        q=req(P4_PORT_RECEIPT);q.port=&old.p;q.port_bytes=sizeof old.p;q.receipt=delayed;
        expect(run(&q).value==PC_OBSOLETE);
        pco_step_result newoffer=step(&old,1,30);
        expect(newoffer.offered&&old.p.offer.token.serial==prev.token.serial+1);
        pc_receipt ack={.kind=PC_ACK,.token=old.p.offer.token,.at=30};
        expect(receipt(&old,&old,ack).value==PC_ACCEPTED);
        unsigned char before[sizeof old],prev_copy[sizeof previous];memcpy(before,&old,sizeof old);memcpy(prev_copy,&previous,sizeof previous);
        for(int stale=0;stale<5;++stale){
            delayed.kind=(pc_receipt_kind)stale;delayed.at=30;
            for(int r=0;r<3;++r){
                q=pair(r==0?P4_PORT_RECEIPT:P4_POLICY_RECEIPT,&old,&old);q.receipt=delayed;
                if(r==0){q.policy=NULL;q.policy_bytes=0;}
                if(r==2){q.policy=&previous;q.policy_bytes=sizeof previous;}
                expect(run(&q).value==PC_IGNORED);expect(bytes_equal(before,&old,sizeof old));expect(bytes_equal(prev_copy,&previous,sizeof previous));
            }
        }
        q=pair(P4_END,&old,&old);q.policy=&previous;q.policy_bytes=sizeof previous;expect(run(&q).value==0);
        q.operation=P4_STOCK;q.flags=1;expect(run(&q).value==0);
        expect(bytes_equal(before,&old,sizeof old));expect(bytes_equal(prev_copy,&previous,sizeof previous));
        // Valid current lease settles even when late old bridge/storage still exists.
        expect(oldbridge.claim==1);
        ack.kind=PC_DONE;ack.route=old.p.offer.goal.cue;ack.quiet=true;
        expect(receipt(&old,&old,ack).value==PC_COMPLETED&&old.p.phase==PC_EMPTY&&old.b.live);
    }
    puts("30 replayed old-receipt operations rejected after a new-life offer; 4 old policy end/stock rejected; 2 current positive controls passed");
    return 0;
}
