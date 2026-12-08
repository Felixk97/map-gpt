package com.maraudersmap.navigation;
/** In-memory evidence only: no coordinates, instructions, images or identifiers retained. */
final class NavEvidence {
    private int routes, errors, lane, junction, cameras, voice, starts, simulated;
    private boolean attached,closed,lastPlanFailed,arrived; private int lastError=-1;
    synchronized void attached(){if(!closed)attached=true;}
    synchronized void event(String name,Object[] args){
        if(closed)return;
        boolean payload=args!=null&&args.length>0&&args[0]!=null;
        switch(name){
            case "onCalculateRouteSuccess": if(nonempty(args)){routes++;lastPlanFailed=false;}break;
            case "onCalculateRouteFailure": lastPlanFailed=true;errors++;if(payload&&args[0] instanceof Integer)lastError=(Integer)args[0];break;
            case "onInitNaviFailure": lastPlanFailed=true;errors++;break;
            case "onArriveDestination": arrived=true;break;
            case "onStartNavi": arrived=false;starts++;if(payload&&Integer.valueOf(2).equals(args[0]))simulated++;break;
            case "onGetNavigationText": if(payload&&args[0] instanceof String&&!((String)args[0]).trim().isEmpty())voice++;break;
            case "showLaneInfo": if(nonempty(args))lane++;break;
            case "showCross": case "showModeCross": if(payload)junction++;break;
            case "updateCameraInfo": if(nonempty(args))cameras++;break;
        }
    }
    private boolean nonempty(Object[] args){return args!=null&&args.length>0&&args[0]!=null&&(!args[0].getClass().isArray()||java.lang.reflect.Array.getLength(args[0])>0);}
    synchronized boolean canReviewDestination(){return !arrived&&simulated==0;}
    synchronized boolean planFailedBeforeStart(){return lastPlanFailed&&starts==0;}
    synchronized boolean unfinishedDriving(){return starts>0&&simulated==0&&!arrived;}
    synchronized boolean interruptedDriving(boolean online){return unfinishedDriving()&&(!online||lastPlanFailed);}
    synchronized void close(){closed=true;}
    synchronized String summary(){return "Listener: "+(attached?"attached":"not attached")+"\nRoute callbacks: "+routes+" · errors: "+errors+(lastError>=0?" (code "+lastError+")":"")+"\nNavigation starts: "+starts+" · simulated: "+simulated+"\nLane events: "+lane+" · junction events: "+junction+"\nCamera events: "+cameras+" · voice events: "+voice+"\nZero events means not observed, not absence of coverage.";}
}
