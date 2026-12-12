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
    private static final String TAG="MarauderStartup";
    private WebView web;
    private android.widget.FrameLayout root;
    private boolean recovery, homeLoaded;
    private int rendererRetries;
    private long openingAt;
    private final StartupBudget startupBudget=new StartupBudget(45000);
    private boolean readyProbePending;
    private Runnable startupTimeout;
    private String providerVersion="unknown";
    private String startupStage="native shell";
    private int launchEpoch;
    private final android.os.Handler main=new android.os.Handler(android.os.Looper.getMainLooper());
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
        root=new android.widget.FrameLayout(this);
        root.setBackgroundColor(0xfff4f7fb);
        android.widget.TextView opening=new android.widget.TextView(this);
        opening.setText("Opening Marauder’s Map…");opening.setGravity(android.view.Gravity.CENTER);opening.setTextSize(18);
        root.addView(opening,new android.widget.FrameLayout.LayoutParams(-1,-1));
        // Attach the native shell first, before touching the WebView provider.
        setContentView(root);
        int epoch=++launchEpoch;
        root.post(()->{if(!isFinishing()&&!isDestroyed()&&epoch==launchEpoch)initializeMap();});
    }
    private void initializeMap(){
        if(recovery||web!=null||!foreground||isFinishing()||isDestroyed())return;
        try{
        openingAt=android.os.SystemClock.elapsedRealtime();
        startupBudget.reset();readyProbePending=false;
        startupStage="window insets";
        if(android.os.Build.VERSION.SDK_INT>=30){
            try{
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
            }catch(RuntimeException|LinkageError e){
                android.util.Log.w(TAG,"Optional window-inset setup failed",e);
                root.setOnApplyWindowInsetsListener(null);
                root.setPadding(0,0,0,0);
                try{getWindow().setDecorFitsSystemWindows(true);}catch(RuntimeException|LinkageError ignored){}
            }
        }
        getWindow().setSoftInputMode(android.view.WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
        root.requestApplyInsets();
        startupStage="WebView creation";
        web=new WebView(this);
        try{android.content.pm.PackageInfo provider=WebView.getCurrentWebViewPackage();if(provider!=null)providerVersion=provider.versionName;}catch(RuntimeException|LinkageError ignored){}
        root.removeAllViews();
        root.addView(web,new android.widget.FrameLayout.LayoutParams(-1,-1));
        startupStage="WebView settings";
        WebSettings s=web.getSettings();s.setJavaScriptEnabled(true);s.setDomStorageEnabled(true);s.setGeolocationEnabled(true);
        s.setUserAgentString(s.getUserAgentString()+" MaraudersMapAndroid/190");
        locationAsked=getPreferences(MODE_PRIVATE).getBoolean("locationAsked",false);
        // Permission state is reconciled only after WebView creation; a vendor
        // provider failure must not prevent the map shell from starting.
        if(!hasPreciseLocation())clearLocationDecision();
        s.setAllowFileAccess(false);s.setAllowContentAccess(false);s.setAllowFileAccessFromFileURLs(false);s.setAllowUniversalAccessFromFileURLs(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);s.setSupportMultipleWindows(false);s.setJavaScriptCanOpenWindowsAutomatically(false);
        s.setCacheMode(WebSettings.LOAD_DEFAULT);
        // Keep cross-site cookies disabled. A failed provider configuration is a
        // startup failure, not a reason to silently weaken the privacy setting.
        android.webkit.CookieManager.getInstance().setAcceptThirdPartyCookies(web,false);
        startupStage="WebView clients";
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
                if(v!=web||recovery)return true;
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
            @Override public void onPageFinished(WebView v,String url){
                if(v!=web||recovery||!MapHomePolicy.homePage(url))return;
                reportConnection();reportKeyboard();
                checkHomeReady(v,launchEpoch);
            }
            @Override public void onReceivedError(WebView v,WebResourceRequest request,android.webkit.WebResourceError error){
                if(v==web&&request.isForMainFrame()&&MapHomePolicy.homePage(request.getUrl().toString()))
                    recover("bundled map page","WebView error "+error.getErrorCode(),null);
            }
            @Override public boolean onRenderProcessGone(WebView v,android.webkit.RenderProcessGoneDetail detail){
                if(v==web){
                    if(rendererRetries==0&&!isFinishing()&&!isDestroyed()){rendererRetries++;retryRenderer(v);}
                    else recover("WebView renderer",detail.didCrash()?"Renderer crashed":"Renderer stopped by Android",null);
                }
                else {if(v.getParent() instanceof android.view.ViewGroup)((android.view.ViewGroup)v.getParent()).removeView(v);v.destroy();}
                return true;
            }
        });
        final WebView created=web;
        web.setWebChromeClient(new WebChromeClient(){
            @Override public void onGeolocationPermissionsShowPrompt(String origin,GeolocationPermissions.Callback callback){
                if(web!=created||recovery||!MapHomePolicy.locationOrigin(origin)||!MapHomePolicy.homePage(web.getUrl())||!foreground||geo!=null){callback.invoke(origin,false,false);return;}
                if(hasLocation()){callback.invoke(origin,hasPreciseLocation(),false);return;}
                geo=callback;geoOrigin=origin;
                requestLocationPermission();
            }
            @Override public void onGeolocationPermissionsHidePrompt(){if(web==created)finishGeo(false); }
        });
        startupStage="bundled map page";
        web.loadUrl(MapHomePolicy.HOME);
        if(foreground)web.onResume();
        armStartupTimeout();
        }catch(RuntimeException|LinkageError e){recover(startupStage,e.getClass().getSimpleName(),e);}
    }
    private void cancelStartupTimeout(){if(startupTimeout!=null){main.removeCallbacks(startupTimeout);startupTimeout=null;}}
    private void armStartupTimeout(){
        cancelStartupTimeout();
        if(!foreground||web==null||homeLoaded||recovery||isFinishing()||isDestroyed())return;
        long now=android.os.SystemClock.elapsedRealtime();startupBudget.resume(now);
        final int epoch=launchEpoch;
        startupTimeout=()->{startupTimeout=null;if(epoch!=launchEpoch||!foreground||homeLoaded||recovery||isFinishing()||isDestroyed())return;
            if(startupBudget.remaining(android.os.SystemClock.elapsedRealtime())==0)recover("bundled map page","Map interface did not initialise in foreground",null);else armStartupTimeout();};
        main.postDelayed(startupTimeout,startupBudget.remaining(now));
    }
    private void checkHomeReady(WebView view,int epoch){
        if(view!=web||epoch!=launchEpoch||!foreground||readyProbePending||recovery||homeLoaded||isFinishing()||isDestroyed())return;
        readyProbePending=true;
        try{
            view.evaluateJavascript("(function(){return !!(window.AndroidMapHome&&document.getElementById('locate')&&document.getElementById('to')&&document.querySelector('.map-wrap')&&document.body.innerText.includes('1.0 RC190'));})()",value->{
                if(view!=web||epoch!=launchEpoch||recovery||homeLoaded)return;
                readyProbePending=false;
                if("true".equals(value)){homeLoaded=true;cancelStartupTimeout();startupBudget.pause(android.os.SystemClock.elapsedRealtime());startupStage="map ready";android.util.Log.i(TAG,"HOME_READY RC190 elapsedMs="+(android.os.SystemClock.elapsedRealtime()-openingAt));if(rendererRetries>0)Toast.makeText(this,"Map reopened. Review your journey before restarting guidance.",Toast.LENGTH_LONG).show();}
                else main.postDelayed(()->checkHomeReady(view,epoch),500);
            });
        }catch(RuntimeException|LinkageError e){recover("map interface",e.getClass().getSimpleName(),e);}
    }
    private void clearLocationDecision(){
        try{
            GeolocationPermissions permissions=GeolocationPermissions.getInstance();
            if(permissions!=null){permissions.clear("https://"+MapHomePolicy.HOST);permissions.clear(MapHomePolicy.HOME);}
        }catch(RuntimeException|LinkageError e){android.util.Log.w(TAG,"Location permission reconciliation unavailable",e);}
    }
    private void retryRenderer(WebView old){
        launchEpoch++;homeLoaded=false;readyProbePending=false;cancelStartupTimeout();main.removeCallbacksAndMessages(null);
        android.util.Log.w(TAG,"RENDERER_RETRY RC190");
        geo=null;geoOrigin=null;locatePending=false;locateToken=-1;
        web=null;
        try{if(old.getParent() instanceof android.view.ViewGroup)((android.view.ViewGroup)old.getParent()).removeView(old);old.destroy();}
        catch(RuntimeException|LinkageError ignored){}
        root.removeAllViews();android.widget.TextView t=new android.widget.TextView(this);
        t.setText("Reopening map… Guidance paused.");t.setGravity(android.view.Gravity.CENTER);root.addView(t,new android.widget.FrameLayout.LayoutParams(-1,-1));
        int epoch=launchEpoch;main.postDelayed(()->{if(epoch==launchEpoch&&!isFinishing()&&!isDestroyed())initializeMap();},350);
    }
    private void recover(String stage,String reason,Throwable error){
        if(recovery||isFinishing()||isDestroyed())return;
        recovery=true;launchEpoch++;homeLoaded=false;readyProbePending=false;cancelStartupTimeout();main.removeCallbacksAndMessages(null);
        android.util.Log.e(TAG,"STARTUP_RECOVERY "+stage+" / "+reason,error);
        // No WebView data, cookies, saved routes or application preferences are deleted.
        unwatch();geo=null;geoOrigin=null;locatePending=false;locateToken=-1;
        WebView old=web;web=null;
        if(old!=null){
            try{if(old.getParent() instanceof android.view.ViewGroup)((android.view.ViewGroup)old.getParent()).removeView(old);old.destroy();}
            catch(RuntimeException|LinkageError ignored){}
        }
        try{if(android.os.Build.VERSION.SDK_INT>=30)getWindow().setDecorFitsSystemWindows(true);}catch(RuntimeException|LinkageError ignored){}
        root.setOnApplyWindowInsetsListener(null);root.setPadding(0,0,0,0);root.removeAllViews();
        android.widget.ScrollView scroll=new android.widget.ScrollView(this);
        android.widget.LinearLayout body=new android.widget.LinearLayout(this);body.setOrientation(android.widget.LinearLayout.VERTICAL);
        int pad=(int)(24*getResources().getDisplayMetrics().density+.5f);body.setPadding(pad,pad,pad,pad);scroll.addView(body);root.addView(scroll,new android.widget.FrameLayout.LayoutParams(-1,-1));
        android.widget.TextView title=new android.widget.TextView(this);title.setText("Unable to open the map");title.setTextSize(23);body.addView(title);
        android.widget.TextView detail=new android.widget.TextView(this);String diagnostic="RC190 · Android "+android.os.Build.VERSION.RELEASE+" (API "+android.os.Build.VERSION.SDK_INT+") · "+stage+" · "+reason+" · WebView "+providerVersion+" · elapsed "+Math.max(0,android.os.SystemClock.elapsedRealtime()-openingAt)+" ms · retries "+rendererRetries;
        detail.setText("Your saved data has not been cleared. Retry the map, or share the diagnostic below.\n\n"+diagnostic);detail.setTextSize(15);detail.setTextIsSelectable(true);body.addView(detail);
        android.widget.Button retry=new android.widget.Button(this);retry.setText("Retry map");retry.setOnClickListener(v->recreate());body.addView(retry);
        android.widget.Button copy=new android.widget.Button(this);copy.setText("Copy diagnostic");copy.setOnClickListener(v->{android.content.ClipboardManager clipboard=getSystemService(android.content.ClipboardManager.class);if(clipboard!=null)clipboard.setPrimaryClip(android.content.ClipData.newPlainText("Map startup diagnostic",diagnostic));});body.addView(copy);
        android.widget.Button browser=new android.widget.Button(this);browser.setText("Open web map instead");browser.setOnClickListener(v->{try{startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse(MapHomePolicy.HOME)));}catch(RuntimeException e){Toast.makeText(this,"No browser available",Toast.LENGTH_SHORT).show();}});body.addView(browser);
        root.requestApplyInsets();
    }
    private boolean hasLocation(){return checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)==PackageManager.PERMISSION_GRANTED||checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION)==PackageManager.PERMISSION_GRANTED;}
    private boolean hasPreciseLocation(){return checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)==PackageManager.PERMISSION_GRANTED;}
    private void finishGeo(boolean allow){if(geo!=null){GeolocationPermissions.Callback cb=geo;String origin=geoOrigin;geo=null;geoOrigin=null;try{cb.invoke(origin,allow&&hasPreciseLocation(),false);}catch(RuntimeException|LinkageError e){android.util.Log.w(TAG,"Location callback unavailable",e);}}}
    private void reportKeyboard(){safeScript("window.AndroidMapHome?.keyboard("+imeVisible+");");}
    private void safeScript(String script){
        if(web==null||recovery||isFinishing()||isDestroyed())return;
        try{if(MapHomePolicy.homePage(web.getUrl()))web.evaluateJavascript(script,null);}
        catch(RuntimeException|LinkageError e){recover("WebView lifecycle",e.getClass().getSimpleName(),e);}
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
        safeScript("window.AndroidMapHome?.locationPermissionResult("+token+","+allowed+","+org.json.JSONObject.quote(message)+");");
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
        if(!hasPreciseLocation()){
            sendLocate(false,"Only approximate location is allowed. Enable precise location for reliable GPS.");
            settingsPrompt("Precise location","Enable precise location in the app's Android permissions, then tap GPS again. You can still enter an origin manually.",android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS,Uri.parse("package:"+getPackageName()));
            return;
        }
        try{
            GeolocationPermissions permissions=GeolocationPermissions.getInstance();
            permissions.clear("https://"+MapHomePolicy.HOST);permissions.allow("https://"+MapHomePolicy.HOST);
            sendLocate(true,"");
        }catch(RuntimeException|LinkageError e){android.util.Log.w(TAG,"WebView location grant unavailable",e);sendLocate(false,"Unable to initialise GPS in WebView. Tap GPS to retry.");}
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
        catch(RuntimeException e){locationRequestPending=false;finishGeo(false);sendLocate(false,"Unable to request location permission. Check Android app settings.");}
    }
    @Override public void onRequestPermissionsResult(int r,String[] p,int[] result){
        super.onRequestPermissionsResult(r,p,result);
        if(r==LOCATION&&locationRequestPending){locationRequestPending=false;finishGeo(!isFinishing()&&hasPreciseLocation());if(!recovery)completeLocate();}
    }
    private boolean online(){
        // Keep the map launcher independent of the optional native AMap workspace.
        try{ConnectivityManager cm=getSystemService(ConnectivityManager.class);NetworkCapabilities caps=cm==null?null:cm.getNetworkCapabilities(cm.getActiveNetwork());return caps!=null&&caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_VALIDATED);}
        catch(RuntimeException e){android.util.Log.w(TAG,"Connectivity unavailable",e);return false;}
    }
    private void reportConnection(){if(web!=null&&!recovery)safeScript("if(window.AndroidMapHome)AndroidMapHome.connection("+online()+");");}
    private void watch(){ConnectivityManager cm=getSystemService(ConnectivityManager.class);if(cm==null||network!=null)return;network=new ConnectivityManager.NetworkCallback(){
        @Override public void onCapabilitiesChanged(Network n,NetworkCapabilities c){runOnUiThread(()->{if(network==this)reportConnection();});}
        @Override public void onLost(Network n){runOnUiThread(()->{if(network==this)reportConnection();});}
    };try{cm.registerDefaultNetworkCallback(network);}catch(RuntimeException e){network=null;}}
    private void unwatch(){ConnectivityManager cm=getSystemService(ConnectivityManager.class);ConnectivityManager.NetworkCallback n=network;network=null;if(cm!=null&&n!=null)try{cm.unregisterNetworkCallback(n);}catch(RuntimeException ignored){}}
    @Override protected void onResume(){
        super.onResume();foreground=true;if(recovery)return;
        try{if(web!=null){if(!hasPreciseLocation())clearLocationDecision();web.onResume();safeScript("window.AndroidMapHome?.resume();");if(web!=null&&!homeLoaded){armStartupTimeout();checkHomeReady(web,launchEpoch);}}
            else{final int epoch=launchEpoch;root.post(()->{if(epoch==launchEpoch)initializeMap();});}
            if(recovery)return;watch();reportConnection();reportKeyboard();if(locatePending&&!locationRequestPending)completeLocate();}
        catch(RuntimeException|LinkageError e){recover("resume",e.getClass().getSimpleName(),e);}
    }
    @Override protected void onPause(){
        foreground=false;startupBudget.pause(android.os.SystemClock.elapsedRealtime());cancelStartupTimeout();unwatch();
        try{if(web!=null&&!recovery){safeScript("window.AndroidMapHome?.pause();");if(web!=null)web.onPause();}}
        catch(RuntimeException|LinkageError e){android.util.Log.w(TAG,"WebView pause failed",e);}
        super.onPause();
    }
    @Override public void onBackPressed(){if(web==null){super.onBackPressed();return;}web.evaluateJavascript("(function(){var d=document.getElementById('settingsDialog');if(d&&d.open){d.close();return true;}return window.AndroidMapHome?.handleBack?.()===true;})()",closed->{if(!"true".equals(closed)&&!isFinishing())new AlertDialog.Builder(this).setTitle("Close map?").setMessage("Stop safely before leaving. Current GPS guidance will end.").setNegativeButton("Stay",null).setPositiveButton("Close",(d,w)->finish()).show();});}
    @Override protected void onDestroy(){launchEpoch++;cancelStartupTimeout();main.removeCallbacksAndMessages(null);unwatch();try{finishGeo(false);if(web!=null){web.stopLoading();web.destroy();}}catch(RuntimeException|LinkageError e){android.util.Log.w(TAG,"WebView cleanup failed",e);}finally{web=null;super.onDestroy();}}
}
