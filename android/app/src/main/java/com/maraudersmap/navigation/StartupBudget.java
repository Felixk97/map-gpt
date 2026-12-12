package com.maraudersmap.navigation;
/** A monotonic foreground-only startup deadline; independent of the Android clock and UI. */
final class StartupBudget {
    private final long limit;
    private long spent, started;
    private boolean running;
    StartupBudget(long limit){if(limit<=0)throw new IllegalArgumentException("positive budget required");this.limit=limit;}
    void reset(){spent=0;started=0;running=false;}
    void resume(long now){if(!running){started=now;running=true;}}
    void pause(long now){if(running){spent=limit-remaining(now);running=false;}}
    long remaining(long now){long delta=running?Math.max(0,now-started):0;return Math.max(0,limit-spent-Math.min(limit,delta));}
}
