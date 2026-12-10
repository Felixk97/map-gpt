package com.maraudersmap.navigation;

import android.Manifest;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.net.Uri;
import android.os.Bundle;
import android.view.View;
import android.webkit.GeolocationPermissions;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;
import java.io.IOException;
import java.util.HashMap;
import java.util.Map;

/** Map-first application, bundled interface; online services use the existing project origin. */
public final class MapHomeActivity extends Activity {
    private static final int LOCATION=170;
    private WebView web;
    private ConnectivityManager.NetworkCallback network;
    private GeolocationPermissions.Callback geo;
    private String geoOrigin;
    private boolean foreground, locationRequestPending, locatePending, imeVisible;
    private boolean locationAsked;
    private long locateToken=-1;
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        // Edge-to-edge on Android 15+ still requires real layout insets. Pad a parent,
        // not the WebView's internal content, so the CSS viewport excludes system bars.
        android.widget.FrameLayout root=new android.widget.FrameLayout(this);
        root.setBackgroundColor(0xfff4f7fb);
        web=new WebView(this);
        root.addView(web,new android.widget.FrameLayout.LayoutParams(-1,-1));
        if(android.os.Build.VERSION.SDK_INT>=30){
            getWindow().setDecorFitsSystemWindows(false);
            android.view.WindowInsetsController controller=getWindow().getInsetsController();
            if(controller!=null)controller.setSystemBarsAppearance(
                android.view.WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS|android.view.WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS,
                android.view.WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS|android.view.WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS);
            root.setOnApplyWindowInsetsListener((v,i)->{
                android.graphics.Insets bars=i.getInsets(android.view.WindowInsets.Type.systemBars()|android.view.WindowInsets.Type.displayCutout());
                android.graphics.Insets ime=i.getInsets(android.view.WindowInsets.Type.ime());
                v.setPadding(bars.left,bars.top,bars.right,Math.max(bars.bottom,ime.bottom));
                boolean visible=i.isVisible(android.view.WindowInsets.Type.ime());
                if(imeVisible!=visible){imeVisible=visible;reportKeyboard();}
                return android.view.WindowInsets.CONSUMED;
            });
        }
        getWindow().setSoftInputMode(android.view.WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
        setContentView(root);root.requestApplyInsets();
        WebSettings s=web.getSettings();s.setJavaScriptEnabled(true);s.setDomStorageEnabled(true);s.setGeolocationEnabled(true);
        s.setUserAgentString(s.getUserAgentString()+" MaraudersMapAndroid/177");
        locationAsked=getPreferences(MODE_PRIVATE).getBoolean("locationAsked",false);
        GeolocationPermissions.getInstance().clear("https://"+MapHomePolicy.HOST);
        GeolocationPermissions.getInstance().clear(MapHomePolicy.HOME);
        s.setAllowFileAccess(false);s.setAllowContentAccess(false);s.setAllowFileAccessFromFileURLs(false);s.setAllowUniversalAccessFromFileURLs(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);s.setSupportMultipleWindows(false);s.setJavaScriptCanOpenWindowsAutomatically(false);
        s.setCacheMode(WebSettings.LOAD_DEFAULT);
        android.webkit.CookieManager.getInstance().setAcceptThirdPartyCookies(web,false);
        web.setWebViewClient(new WebViewClient(){
            @Override public WebResourceResponse shouldInterceptRequest(WebView v,WebResourceRequest r){
                if(!"GET".equals(r.getMethod()))return null;
                String file=MapHomePolicy.localFile(r.getUrl().toString());if(file==null)return null;
                try{
                    String mime=OfflineWorkspacePolicy.mime(file);
                    Map<String,String> headers=new HashMap<>();headers.put("X-Content-Type-Options","nosniff");headers.put("Cache-Control","no-store");
                    return new WebResourceResponse(mime,mime.startsWith("text/")||mime.equals("application/javascript")||mime.equals("application/json")?"UTF-8":null,200,"OK",headers,getAssets().open("workspace/home/"+file));
                }catch(IOException missing){return null;}
            }
            @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){
                if(!r.isForMainFrame())return false;
                String url=r.getUrl().toString();
                long token=MapHomePolicy.locationRequestToken(url);
                if(token>=0){
                    if(foreground&&MapHomePolicy.homePage(v.getUrl()))requestLocate(token);
                    return true;
                }
                if(MapHomePolicy.homePage(url))return false;
                if(MapHomePolicy.manualOffline(url)){Toast.makeText(MapHomeActivity.this,"Manual offline maps are paused in this version.",Toast.LENGTH_SHORT).show();return true;}
                if(r.hasGesture()&&("https".equals(r.getUrl().getScheme())||"tel".equals(r.getUrl().getScheme())))try{
                    startActivity(new Intent("tel".equals(r.getUrl().getScheme())?Intent.ACTION_DIAL:Intent.ACTION_VIEW,r.getUrl()));
                }catch(RuntimeException ignored){}
                return true;
            }
            @Override public void onPageFinished(WebView v,String url){if(MapHomePolicy.homePage(url)){reportConnection();reportKeyboard();}}
        });
        web.setWebChromeClient(new WebChromeClient(){
            @Override public void onGeolocationPermissionsShowPrompt(String origin,GeolocationPermissions.Callback callback){
                if(!MapHomePolicy.locationOrigin(origin)||!MapHomePolicy.homePage(web.getUrl())||!foreground||geo!=null){callback.invoke(origin,false,false);return;}
                if(hasLocation()){callback.invoke(origin,true,false);return;}
                geo=callback;geoOrigin=origin;
                requestLocationPermission();
            }
            @Override public void onGeolocationPermissionsHidePrompt(){finishGeo(false);}
        });
        web.loadUrl(MapHomePolicy.HOME);
    }
    private boolean hasLocation(){return checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)==PackageManager.PERMISSION_GRANTED||checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION)==PackageManager.PERMISSION_GRANTED;}
    private void finishGeo(boolean allow){if(geo!=null){GeolocationPermissions.Callback cb=geo;String origin=geoOrigin;geo=null;geoOrigin=null;cb.invoke(origin,allow,false);}}
    private void reportKeyboard(){
        if(web!=null&&MapHomePolicy.homePage(web.getUrl()))web.evaluateJavascript("window.AndroidMapHome?.keyboard("+imeVisible+");",null);
    }
    private boolean locationEnabled(){
        android.location.LocationManager manager=getSystemService(android.location.LocationManager.class);
        if(manager==null)return false;
        try{
            if(android.os.Build.VERSION.SDK_INT>=28)return manager.isLocationEnabled();
            return manager.isProviderEnabled(android.location.LocationManager.GPS_PROVIDER)||manager.isProviderEnabled(android.location.LocationManager.NETWORK_PROVIDER);
        }catch(RuntimeException e){return false;}
    }
    private void settingsPrompt(String title,String message,String action,Uri data){
        if(isFinishing()||isDestroyed())return;
        new AlertDialog.Builder(this).setTitle(title).setMessage(message).setNegativeButton("Not now",null)
          .setPositiveButton("Open settings",(d,w)->{try{Intent i=new Intent(action);if(data!=null)i.setData(data);startActivity(i);}catch(RuntimeException ignored){}}).show();
    }
    private void sendLocate(boolean allowed,String message){
        long token=locateToken;locateToken=-1;locatePending=false;
        if(web!=null&&MapHomePolicy.homePage(web.getUrl())&&!isFinishing())
            web.evaluateJavascript("window.AndroidMapHome?.locationPermissionResult("+token+","+allowed+","+org.json.JSONObject.quote(message)+");",null);
    }
    private void completeLocate(){
        if(!locatePending||!foreground||isFinishing())return;
        if(!hasLocation()){
            sendLocate(false,"Location access denied. Allow precise location in Android app settings and tap Locate again.");
            if(locationAsked&&!shouldShowRequestPermissionRationale(Manifest.permission.ACCESS_FINE_LOCATION))
                settingsPrompt("Location permission","Allow location access while using Marauder’s Map, then tap the location button again.",android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS,Uri.parse("package:"+getPackageName()));
            return;
        }
        if(!locationEnabled()){
            sendLocate(false,"Location services are turned off. Enable them and tap Locate again.");
            settingsPrompt("Turn on location","Enable your phone’s location service for GPS navigation.",android.provider.Settings.ACTION_LOCATION_SOURCE_SETTINGS,null);
            return;
        }
        // The user explicitly requested GPS and Android granted location access.
        // Clear stale WebView decisions, then grant only the bundled application's origin.
        GeolocationPermissions permissions=GeolocationPermissions.getInstance();
        permissions.clear("https://"+MapHomePolicy.HOST);
        permissions.allow("https://"+MapHomePolicy.HOST);
        boolean precise=checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)==PackageManager.PERMISSION_GRANTED;
        if(!precise){
            sendLocate(false,"Only approximate location is allowed. Enable precise location for reliable GPS.");
            settingsPrompt("Precise location","Enable precise location in the app's Android permissions, then tap GPS again. You can still enter an origin manually.",android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS,Uri.parse("package:"+getPackageName()));
            return;
        }
        sendLocate(true,"");
    }
    private void requestLocate(long token){
        locateToken=token;locatePending=true;
        if(locationRequestPending)return;
        if(hasLocation()){completeLocate();return;}
        if(locationAsked&&!shouldShowRequestPermissionRationale(Manifest.permission.ACCESS_FINE_LOCATION)&&!locationRequestPending){completeLocate();return;}
        requestLocationPermission();
    }
    private void requestLocationPermission(){
        if(locationRequestPending)return;
        locationRequestPending=true;locationAsked=true;
        getPreferences(MODE_PRIVATE).edit().putBoolean("locationAsked",true).apply();
        try{requestPermissions(new String[]{Manifest.permission.ACCESS_FINE_LOCATION,Manifest.permission.ACCESS_COARSE_LOCATION},LOCATION);}
        catch(RuntimeException e){locationRequestPending=false;finishGeo(false);completeLocate();}
    }
    @Override public void onRequestPermissionsResult(int r,String[] p,int[] result){
        super.onRequestPermissionsResult(r,p,result);
        if(r==LOCATION){locationRequestPending=false;finishGeo(!isFinishing()&&hasLocation());completeLocate();}
    }
    private void reportConnection(){if(web!=null&&MapHomePolicy.homePage(web.getUrl()))web.evaluateJavascript("if(window.AndroidMapHome)AndroidMapHome.connection("+OfflineHubActivity.online(this)+");",null);}
    private void watch(){ConnectivityManager cm=getSystemService(ConnectivityManager.class);if(cm==null||network!=null)return;network=new ConnectivityManager.NetworkCallback(){
        @Override public void onCapabilitiesChanged(Network n,NetworkCapabilities c){runOnUiThread(()->{if(network==this)reportConnection();});}
        @Override public void onLost(Network n){runOnUiThread(()->{if(network==this)reportConnection();});}
    };try{cm.registerDefaultNetworkCallback(network);}catch(RuntimeException e){network=null;}}
    private void unwatch(){ConnectivityManager cm=getSystemService(ConnectivityManager.class);ConnectivityManager.NetworkCallback n=network;network=null;if(cm!=null&&n!=null)try{cm.unregisterNetworkCallback(n);}catch(RuntimeException ignored){}}
    @Override protected void onResume(){super.onResume();foreground=true;if(!hasLocation()){GeolocationPermissions.getInstance().clear("https://"+MapHomePolicy.HOST);GeolocationPermissions.getInstance().clear(MapHomePolicy.HOME);}if(web!=null){web.onResume();web.evaluateJavascript("window.AndroidMapHome?.resume();",null);}watch();reportConnection();reportKeyboard();if(locatePending&&!locationRequestPending)completeLocate();}
    @Override protected void onPause(){foreground=false;unwatch();if(web!=null){web.evaluateJavascript("window.AndroidMapHome?.pause();",null);web.onPause();}super.onPause();}
    @Override public void onBackPressed(){if(web==null)return;web.evaluateJavascript("(function(){var d=document.getElementById('settingsDialog');if(d&&d.open){d.close();return true;}return window.AndroidMapHome?.handleBack?.()===true;})()",closed->{if(!"true".equals(closed)&&!isFinishing())new AlertDialog.Builder(this).setTitle("Close map?").setMessage("Stop safely before leaving. Current GPS guidance will end.").setNegativeButton("Stay",null).setPositiveButton("Close",(d,w)->finish()).show();});}
    @Override protected void onDestroy(){unwatch();finishGeo(false);if(web!=null){web.stopLoading();web.destroy();web=null;}super.onDestroy();}
}
