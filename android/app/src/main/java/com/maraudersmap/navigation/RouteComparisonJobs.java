package com.maraudersmap.navigation;

/** UI-thread owned latest-request slot. Workers only read their own cancellation flag. */
final class RouteComparisonJobs {
    static final class Job {
        final String id;
        private volatile boolean cancelled;
        Job(String id){this.id=id;}
        boolean cancelled(){return cancelled;}
    }
    private Job active;
    Job replace(String id){clear();return active=new Job(id);}
    boolean cancel(String id){if(active==null||!active.id.equals(id))return false;clear();return true;}
    boolean finish(Job job){if(active!=job||job.cancelled())return false;active=null;return true;}
    void clear(){if(active!=null)active.cancelled=true;active=null;}
}
