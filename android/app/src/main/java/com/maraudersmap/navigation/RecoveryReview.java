package com.maraudersmap.navigation;
/** Short-lived saved-instance-state review. Never resumes GPS or validates arrival. */
final class RecoveryReview {
    static final long MAX_AGE=60*60*1000L;
    static boolean fresh(long saved,long now){return saved>0&&now>=saved&&now-saved<=MAX_AGE;}
    static boolean generic(boolean explicitlyUnknown,long saved,long now){return explicitlyUnknown&&fresh(saved,now);}
    static RouteInput restore(double lat,double lon,long saved,long now){
        if(!fresh(saved,now))return null;
        try{return OfflinePolicy.localTarget(new RouteInput(lat,lon));}catch(IllegalArgumentException e){return null;}
    }
}
