package com.maraudersmap.navigation;
public final class RouteRecoveryTest {
    private static void expect(boolean value){if(!value)throw new AssertionError();}
    public static void main(String[] args){
        RouteInput kl=new RouteInput(3.134,101.6863);
        expect(OfflinePolicy.localTarget(kl)==kl);
        expect(OfflinePolicy.localTarget(null)==null);
        expect(OfflinePolicy.localTarget(new RouteInput(1.29,103.85))!=null); // bounds only, not geographic coverage
        expect(OfflinePolicy.localTarget(new RouteInput(13.75,100.5))==null);
        NavEvidence evidence=new NavEvidence();
        expect(!evidence.planFailedBeforeStart());
        evidence.event("onInitNaviFailure",null);
        expect(evidence.planFailedBeforeStart());
        evidence.event("onCalculateRouteSuccess",new Object[]{new int[]{7}});
        expect(!evidence.planFailedBeforeStart());
        evidence.event("onCalculateRouteFailure",new Object[]{42});
        expect(evidence.planFailedBeforeStart());
        evidence.event("onStartNavi",new Object[]{1});
        evidence.event("onCalculateRouteFailure",new Object[]{42});
        expect(!evidence.planFailedBeforeStart());
        expect(evidence.interruptedDriving(true));
        evidence.event("onArriveDestination",null);
        expect(!evidence.interruptedDriving(false));
        NavEvidence simulation=new NavEvidence();simulation.event("onStartNavi",new Object[]{2});expect(!simulation.interruptedDriving(false));
        NavEvidence drive=new NavEvidence();drive.event("onStartNavi",new Object[]{1});expect(drive.interruptedDriving(false));expect(!drive.interruptedDriving(true));
        System.out.println("PASS: fallback only after a failed pre-trip planner or an explicit valid destination");
    }
}
