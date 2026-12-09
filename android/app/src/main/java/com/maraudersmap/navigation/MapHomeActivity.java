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
    private boolean foreground;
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
                return android.view.WindowInsets.CONSUMED;
            });
        }
        getWindow().setSoftInputMode(android.view.WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
        setContentView(root);root.requestApplyInsets();
        WebSettings s=web.getSettings();s.setJavaScriptEnabled(true);s.setDomStorageEnabled(true);s.setGeolocationEnabled(true);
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
                String url=r.getUrl().toString();if(MapHomePolicy.homePage(url))return false;
                if(MapHomePolicy.manualOffline(url)){Toast.makeText(MapHomeActivity.this,"Manual offline maps are paused in this version.",Toast.LENGTH_SHORT).show();return true;}
                if(r.hasGesture()&&("https".equals(r.getUrl().getScheme())||"tel".equals(r.getUrl().getScheme())))try{
                    startActivity(new Intent("tel".equals(r.getUrl().getScheme())?Intent.ACTION_DIAL:Intent.ACTION_VIEW,r.getUrl()));
                }catch(RuntimeException ignored){}
                return true;
            }
            @Override public void onPageFinished(WebView v,String url){if(MapHomePolicy.homePage(url))reportConnection();}
        });
        web.setWebChromeClient(new WebChromeClient(){
            @Override public void onGeolocationPermissionsShowPrompt(String origin,GeolocationPermissions.Callback callback){
                if(!("https://"+MapHomePolicy.HOST).equals(origin)||!foreground||geo!=null){callback.invoke(origin,false,false);return;}
                if(hasLocation()){callback.invoke(origin,true,false);return;}
                geo=callback;geoOrigin=origin;
                requestPermissions(new String[]{Manifest.permission.ACCESS_FINE_LOCATION,Manifest.permission.ACCESS_COARSE_LOCATION},LOCATION);
            }
            @Override public void onGeolocationPermissionsHidePrompt(){finishGeo(false);}
        });
        web.loadUrl(MapHomePolicy.HOME);
    }
    private boolean hasLocation(){return checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)==PackageManager.PERMISSION_GRANTED||checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION)==PackageManager.PERMISSION_GRANTED;}
    private void finishGeo(boolean allow){if(geo!=null){GeolocationPermissions.Callback cb=geo;String origin=geoOrigin;geo=null;geoOrigin=null;cb.invoke(origin,allow,false);}}
    @Override public void onRequestPermissionsResult(int r,String[] p,int[] result){super.onRequestPermissionsResult(r,p,result);if(r==LOCATION)finishGeo(!isFinishing()&&hasLocation());}
    private void reportConnection(){if(web!=null&&MapHomePolicy.homePage(web.getUrl()))web.evaluateJavascript("if(window.AndroidMapHome)AndroidMapHome.connection("+OfflineHubActivity.online(this)+");",null);}
    private void watch(){ConnectivityManager cm=getSystemService(ConnectivityManager.class);if(cm==null||network!=null)return;network=new ConnectivityManager.NetworkCallback(){
        @Override public void onCapabilitiesChanged(Network n,NetworkCapabilities c){runOnUiThread(()->{if(network==this)reportConnection();});}
        @Override public void onLost(Network n){runOnUiThread(()->{if(network==this)reportConnection();});}
    };try{cm.registerDefaultNetworkCallback(network);}catch(RuntimeException e){network=null;}}
    private void unwatch(){ConnectivityManager cm=getSystemService(ConnectivityManager.class);ConnectivityManager.NetworkCallback n=network;network=null;if(cm!=null&&n!=null)try{cm.unregisterNetworkCallback(n);}catch(RuntimeException ignored){}}
    @Override protected void onResume(){super.onResume();foreground=true;if(web!=null){web.onResume();web.evaluateJavascript("window.AndroidMapHome?.resume();",null);}watch();reportConnection();}
    @Override protected void onPause(){foreground=false;unwatch();if(web!=null){web.evaluateJavascript("window.AndroidMapHome?.pause();",null);web.onPause();}super.onPause();}
    @Override public void onBackPressed(){if(web==null)return;web.evaluateJavascript("(function(){var d=document.getElementById('settingsDialog');if(d&&d.open){d.close();return true;}return false;})()",closed->{if(!"true".equals(closed)&&!isFinishing())new AlertDialog.Builder(this).setTitle("Close map?").setMessage("Stop safely before leaving. Current GPS guidance will end.").setNegativeButton("Stay",null).setPositiveButton("Close",(d,w)->finish()).show();});}
    @Override protected void onDestroy(){unwatch();finishGeo(false);if(web!=null){web.stopLoading();web.destroy();web=null;}super.onDestroy();}
}
