package com.maraudersmap.navigation;
public final class RouteComparisonJobsTest {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    public static void main(String[] args){
        RouteComparisonJobs jobs=new RouteComparisonJobs();
        var first=jobs.replace("1");check(!first.cancelled());
        var second=jobs.replace("2");check(first.cancelled());check(!second.cancelled());
        check(!jobs.finish(first));check(!jobs.cancel("1"));check(!second.cancelled());
        check(jobs.cancel("2"));check(second.cancelled());check(!jobs.finish(second));
        var third=jobs.replace("3");check(jobs.finish(third));check(!jobs.cancel("3"));
        var fourth=jobs.replace("4");jobs.clear();check(fourth.cancelled());check(!jobs.finish(fourth));
        // Same identifier from a new page must not let an old completion clear the new job.
        var old=jobs.replace("1");var current=jobs.replace("1");check(!jobs.finish(old));check(jobs.finish(current));
        System.out.println("Latest-request and cancellation checks passed");
    }
}
