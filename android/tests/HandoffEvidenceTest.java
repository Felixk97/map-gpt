package com.maraudersmap.navigation;
public final class HandoffEvidenceTest {
  static int checks;
  static void check(boolean ok){if(!ok)throw new AssertionError("check "+(checks+1));checks++;}
  static void reject(String url){try{Handoff.parse(url);throw new AssertionError("accepted bad URL");}catch(IllegalArgumentException e){checks++;}}
  public static void main(String[] args){
    RouteInput r=Handoff.parse("maraudersmap://drive/?lat=3.134000&lon=101.686300");check(r.lat==3.134&&r.lon==101.6863);
    check(Handoff.parse("maraudersmap://drive/?lon=-180&lat=-90").lat==-90);
    for(String bad:new String[]{null,"","https://drive/?lat=3&lon=101","maraudersmap://evil/?lat=3&lon=101","maraudersmap://drive/?lat=3&lat=4&lon=101","maraudersmap://drive/?lat=3&lon=101&start=true","maraudersmap://drive/?lat=91&lon=101","maraudersmap://drive/?lat=3&lon=181","maraudersmap://drive/?lat=NaN&lon=101","maraudersmap://drive/?lat=3&lon=101#start","maraudersmap://drive:123/?lat=3&lon=101","maraudersmap://x@drive/?lat=3&lon=101","maraudersmap://drive/x?lat=3&lon=101","maraudersmap://drive/?lat=3%2e0&lon=101","maraudersmap://drive/?lat=3","maraudersmap://drive/?lat=3&lon=101&"})reject(bad);
    NavEvidence n=new NavEvidence();n.attached();n.event("onCalculateRouteSuccess",new Object[]{new int[]{12}});n.event("onCalculateRouteSuccess",new Object[]{new int[]{}});n.event("onStartNavi",new Object[]{2});n.event("showLaneInfo",new Object[]{new Object()});n.event("showLaneInfo",new Object[]{new Object[]{}});n.event("showCross",new Object[]{null});n.event("showModeCross",new Object[]{new Object()});n.event("updateCameraInfo",new Object[]{new Object[]{new Object()}});n.event("onGetNavigationText",new Object[]{"Private text"});n.event("onCalculateRouteFailure",new Object[]{42});String s=n.summary();
    check(s.contains("Listener: attached"));check(s.contains("Route callbacks: 1 · errors: 1 (code 42)"));check(s.contains("Navigation starts: 1 · simulated: 1"));check(s.contains("Lane events: 1 · junction events: 1"));check(s.contains("Camera events: 1 · voice events: 1"));check(!s.contains("Private text"));n.close();n.event("showLaneInfo",new Object[]{new Object()});check(n.summary().equals(s));
    System.out.println(checks+"/"+checks+" handoff and evidence checks passed");
  }
}
