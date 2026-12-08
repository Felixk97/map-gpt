package com.maraudersmap.navigation;
public final class OfflinePolicyTest {
  static int n;
  static void check(boolean v){if(!v)throw new AssertionError("check "+(n+1));n++;}
  public static void main(String[] a){
    for(boolean network:new boolean[]{false,true}){
      check(OfflinePolicy.choose(network,true)==OfflinePolicy.Choice.KEEP_ACTIVE);
      check(OfflinePolicy.choose(network,false)==(network?OfflinePolicy.Choice.ONLINE_SDK:OfflinePolicy.Choice.LOCAL_BROWSER));
      for(boolean key:new boolean[]{false,true})for(boolean consent:new boolean[]{false,true})for(boolean download:new boolean[]{false,true})
        check(OfflinePolicy.canOpenAmap(key,consent,download,network)==(key&&consent&&(!download||network)));
    }
    check(OfflinePolicy.validKey("a".repeat(32)));check(!OfflinePolicy.validKey("0".repeat(32)));check(!OfflinePolicy.validKey(null));check(!OfflinePolicy.validKey("a".repeat(31)));check(!OfflinePolicy.validKey("x ".repeat(16)));
    check(OfflinePolicy.AREAS.equals("https://jalantuju.netlify.app/offline-area.html"));check(OfflinePolicy.ROUTES.equals("https://jalantuju.netlify.app/offline-nav.html"));
    System.out.println(n+"/"+n+" offline policy checks passed");
  }
}
