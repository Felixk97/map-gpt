package com.maraudersmap.navigation;
public final class MapHomePolicyTest {
 static void check(boolean v){if(!v)throw new AssertionError();}
 public static void main(String[] args){
 String h=MapHomePolicy.HOME;
 check(MapHomePolicy.locationOrigin("https://jalantuju.netlify.app"));check(MapHomePolicy.locationOrigin(h));
 check(!MapHomePolicy.locationOrigin(h+"assets/x"));check(!MapHomePolicy.locationOrigin("https://jalantuju.netlify.app.evil"));
 check(MapHomePolicy.locationRequestToken(h+"__android_location_permission?request=123")==123);
 check(MapHomePolicy.locationRequestToken(h+"__android_location_permission")<0);
 check(MapHomePolicy.locationRequestToken(h+"__android_location_permission?request=1&x=2")<0);
 check(MapHomePolicy.locationRequestToken(h+"__android_location_permission?request=-1")<0);
 check(MapHomePolicy.locationRequestToken(h+"__android_location_permission?request=9999999999999999")<0);
 check(MapHomePolicy.locationRequestToken("https://example.com/__android_location_permission?request=1")<0);
 check(!MapHomePolicy.homePage(null));check(MapHomePolicy.homePage(h));check(MapHomePolicy.homePage(h+"index.html?basemap=basic"));
 check("assets/maplibre-loader.js".equals(MapHomePolicy.localFile(h+"assets/maplibre-loader.js?v=1")));
 check(MapHomePolicy.localFile(h+".netlify/functions/routing")==null);
 check(MapHomePolicy.localFile(h+"assets/../private")==null);
 check(MapHomePolicy.localFile(h+"assets/%2e%2e/private")==null);
 check(MapHomePolicy.localFile("https://jalantuju.netlify.app.evil/")==null);
 check(MapHomePolicy.localFile("http://jalantuju.netlify.app/")==null);
 check(MapHomePolicy.manualOffline(h+"offline-area.html?custom=1"));check(!MapHomePolicy.manualOffline(h+"index.html"));
 System.out.println("PASS: map home origin and manual offline navigation policy");
 }
}
