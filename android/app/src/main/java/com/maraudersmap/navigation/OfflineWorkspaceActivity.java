package com.maraudersmap.navigation;

import android.Manifest;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.os.Bundle;
import android.webkit.*;
import android.widget.*;
import java.io.*;
import java.net.*;
import java.util.*;
import java.util.concurrent.*;

/** APK-owned, HTTPS-origin local workspace; origin-bound comparison message channel and no access to browser or Amap storage. */
public final class OfflineWorkspaceActivity extends Activity {
    private static final int GPS=139;
    private static final String CSP="default-src 'self'; script-src 'self' 'unsafe-inline' blob:; worker-src 'self' blob:; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob: https://tiles.openfreemap.org https://s3.amazonaws.com; connect-src 'self' https://tiles.openfreemap.org https://s3.amazonaws.com https://overpass-api.de; font-src 'self' data: https://tiles.openfreemap.org; object-src 'none'; frame-src 'self'; base-uri 'self'; form-action 'none'";
    private WebMessagePort routePort; private volatile int routeGeneration; private final RouteComparisonJobs routeJobs=new RouteComparisonJobs();
    private final ThreadPoolExecutor routeExecutor=new ThreadPoolExecutor(1,1,0L,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(1));
    private WebView web; private TextView connectionNote; private ConnectivityManager.NetworkCallback callback; private boolean downloadMode,foreground; private GeolocationPermissions.Callback geo; private String geoOrigin;
    @Override public void onCreate(Bundle state){super.onCreate(state);downloadMode=getIntent().getBooleanExtra("download",false);
        LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);
        if(android.os.Build.VERSION.SDK_INT>=30)root.setOnApplyWindowInsetsListener((v,i)->{android.graphics.Insets b=i.getInsets(android.view.WindowInsets.Type.systemBars());v.setPadding(b.left,b.top,b.right,b.bottom);return i;});
        Button back=new Button(this);back.setText("Offline maps · Return to hub");back.setAllCaps(false);back.setOnClickListener(v->leave());root.addView(back);
        connectionNote=new TextView(this);root.addView(connectionNote);
        // Do not create a service worker: the offline shell ships in the APK. Block workers' network fallback.
        web=new WebView(this);root.addView(web,new LinearLayout.LayoutParams(-1,0,1));setContentView(root);
        WebSettings s=web.getSettings();s.setJavaScriptEnabled(true);s.setDomStorageEnabled(true);s.setGeolocationEnabled(true);s.setAllowFileAccess(false);s.setAllowContentAccess(false);s.setAllowFileAccessFromFileURLs(false);s.setAllowUniversalAccessFromFileURLs(false);s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);s.setSupportMultipleWindows(false);s.setJavaScriptCanOpenWindowsAutomatically(false);s.setBlockNetworkLoads(false);android.webkit.CookieManager.getInstance().setAcceptThirdPartyCookies(web,false);
        web.setWebViewClient(new WebViewClient(){
            @Override public WebResourceResponse shouldInterceptRequest(WebView v,WebResourceRequest r){return intercept(r,downloadMode);}
            @Override public void onPageFinished(WebView v,String url){if(OfflineWorkspacePolicy.localPath(url)!=null)refreshConnection();if("offline-area.html".equals(OfflineWorkspacePolicy.localPath(url)))openRouteChannel(v);}
            @Override public void onPageStarted(WebView v,String url,android.graphics.Bitmap icon){closeRouteChannel();}
            @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){if(!r.isForMainFrame())return OfflineWorkspacePolicy.localPath(r.getUrl().toString())==null;return navigate(r.getUrl());}
        });
        web.setWebChromeClient(new WebChromeClient(){@Override public void onGeolocationPermissionsShowPrompt(String origin,GeolocationPermissions.Callback cb){
            if(!("https://"+OfflineWorkspacePolicy.HOST).equals(origin)||geo!=null){cb.invoke(origin,false,false);return;}
            geo=cb;geoOrigin=origin;new AlertDialog.Builder(OfflineWorkspaceActivity.this).setTitle("Allow local map GPS?").setMessage("Location is used by the downloaded-map workspace. Keep the app open, and set or change routes only when safely stopped.").setNegativeButton("Cancel",(d,w)->finishGeo(false)).setPositiveButton("Allow",(d,w)->{if(checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)==PackageManager.PERMISSION_GRANTED)finishGeo(true);else requestPermissions(new String[]{Manifest.permission.ACCESS_FINE_LOCATION,Manifest.permission.ACCESS_COARSE_LOCATION},GPS);}).setOnCancelListener(d->finishGeo(false)).show();
        }});
        RouteInput target=null;try{target=new RouteInput(getIntent().getDoubleExtra("lat",Double.NaN),getIntent().getDoubleExtra("lon",Double.NaN));}catch(IllegalArgumentException ignored){}
        // No automatic GPS or route start, including after activity recreation.
        String review=state==null||downloadMode?null:OfflineWorkspacePolicy.savedRouteReview(state.getString("savedRouteReview"));
        web.loadUrl(review!=null?review:OfflineWorkspacePolicy.entry(getIntent().getBooleanExtra("routes",false),downloadMode,target));
    }
    private void closeRouteChannel(){routeGeneration++;routeJobs.clear();routeExecutor.getQueue().clear();if(routePort!=null){try{routePort.close();}catch(RuntimeException ignored){}routePort=null;}}
    private void openRouteChannel(WebView view){
        closeRouteChannel();if(view!=web||!"offline-area.html".equals(OfflineWorkspacePolicy.localPath(view.getUrl())))return;
        WebMessagePort[] pair=null;
        try{
            pair=view.createWebMessageChannel();routePort=pair[0];final int generation=routeGeneration;
            routePort.setWebMessageCallback(new WebMessagePort.WebMessageCallback(){@Override public void onMessage(WebMessagePort port,WebMessage message){
                if(!foreground||port!=routePort||generation!=routeGeneration||web==null||!"offline-area.html".equals(OfflineWorkspacePolicy.localPath(web.getUrl())))return;
                String data=message.getData();if(data==null||data.length()>NativeRouteComparison.MAX_CHARS+16||message.getPorts()!=null&&message.getPorts().length!=0)return;
                if(data.startsWith("cancel\n")){
                    String id=data.substring(7);if(id.matches("[0-9]{1,12}")&&routeJobs.cancel(id))routeExecutor.getQueue().clear();return;
                }
                int split=data.indexOf('\n');if(split<1||split>12)return;String id=data.substring(0,split);if(!id.matches("[0-9]{1,12}"))return;
                RouteComparisonJobs.Job job=routeJobs.replace(id);routeExecutor.getQueue().clear();String graph=data.substring(split+1);
                try{routeExecutor.execute(()->{String result=NativeRouteComparison.run(graph,()->job.cancelled()||generation!=routeGeneration||Thread.currentThread().isInterrupted());runOnUiThread(()->{if(foreground&&generation==routeGeneration&&port==routePort&&routeJobs.finish(job))replyRoute(port,id,result);});});}catch(RejectedExecutionException e){if(routeJobs.finish(job))replyRoute(port,id,"busy");}
            }});
            view.postWebMessage(new WebMessage("marauder-native-route-v1",new WebMessagePort[]{pair[1]}),Uri.parse("https://"+OfflineWorkspacePolicy.HOST));
        }catch(RuntimeException ignored){closeRouteChannel();if(pair!=null)try{pair[1].close();}catch(RuntimeException ignoredAgain){}}
    }
    private void replyRoute(WebMessagePort port,String id,String result){try{port.postMessage(new WebMessage(id+"\n"+result));}catch(RuntimeException ignored){}}
    private void finishGeo(boolean allowed){if(geo!=null){geo.invoke(geoOrigin,allowed,false);geo=null;geoOrigin=null;}}
    @Override public void onRequestPermissionsResult(int r,String[] p,int[] result){super.onRequestPermissionsResult(r,p,result);if(r==GPS)finishGeo(checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)==PackageManager.PERMISSION_GRANTED);}
    private boolean navigate(Uri u){String local=OfflineWorkspacePolicy.localPath(u.toString());if(local!=null&&OfflineWorkspacePolicy.PAGES.contains(local))return false;
        if(OfflineWorkspacePolicy.amapDownloadLink(u.toString())){
            if(!downloadMode||!OfflineHubActivity.online(this)){message("Open download mode and reconnect to manage Amap city packages.");return true;}
            new AlertDialog.Builder(this).setTitle("Optional Amap city download?").setMessage("Your local map remains saved. Amap uses a separate city catalogue and storage. Coverage may differ. No download starts until you choose a city in the authorised SDK.").setNegativeButton("Stay",null).setPositiveButton("Open Amap options",(d,w)->{if(!OfflineHubActivity.online(this)){message("Connection lost. Local map retained.");return;}try{startActivity(new Intent(this,OfflineHubActivity.class).putExtra("amapNext",true));}catch(RuntimeException e){message("Amap options unavailable. Local map retained.");}}).show();return true;
        }
        if("https".equals(u.getScheme())&&OfflineWorkspacePolicy.HOST.equals(u.getHost())&&"/maps/online-handoff.html".equals(u.getPath())){
            try{OfflineWorkspacePolicy.OnlineReview review=OfflineWorkspacePolicy.onlineReview(u.toString());if(!OfflineHubActivity.online(this)){message("Reconnect before opening online planning.");return true;}new AlertDialog.Builder(this).setTitle("Open online route planner?").setMessage("Only continue when safely stopped. Previous road preference: "+review.description()+". This preference is NOT automatically applied by Amap. Review it in the online route planner before starting. Saved offline route stays available.").setNegativeButton("Cancel",null).setPositiveButton("Open planner",(d,w)->{if(!OfflineHubActivity.online(this)){message("Connection lost. Offline workspace retained.");return;}try{Intent i=new Intent(this,MainActivity.class).setAction(Intent.ACTION_VIEW).setData(Uri.parse(review.destinationLink())).addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP);startActivity(i);finish();}catch(RuntimeException e){message("Online planner unavailable. Offline workspace retained.");}}).show();}catch(Exception e){message("Invalid destination. Offline workspace retained.");}return true;
        }
        message("External or online page blocked in the local workspace. Return to the hub when safely stopped.");return true;
    }
    private void message(String text){Toast.makeText(this,text,Toast.LENGTH_LONG).show();}
    private WebResourceResponse intercept(WebResourceRequest r,boolean allowDownloads){String url=r.getUrl().toString();String path=OfflineWorkspacePolicy.localPath(url);if(!"GET".equals(r.getMethod())){if(allowDownloads&&OfflineHubActivity.online(this)&&!r.isForMainFrame()&&"POST".equals(r.getMethod())&&OfflineWorkspacePolicy.overpass(url))return null;return error(403,"Forbidden");}
        if(path!=null){boolean remote=allowDownloads&&OfflineHubActivity.online(this)&&OfflineWorkspacePolicy.publicData(path);
            if(remote){WebResourceResponse result=publicJson(path);if(result!=null)return result;}
            try{return response(path,200,"OK",getAssets().open("workspace/"+path));}catch(IOException e){return error(404,"Not found");}
        }
        if(allowDownloads&&OfflineHubActivity.online(this)&&!r.isForMainFrame()&&OfflineWorkspacePolicy.remoteAsset(url))return null;
        return error(403,"Forbidden");
    }
    // Only fixed public JSON paths are fetched from the project's published data host; no redirects, cookies, tokens, or arbitrary URL.
    private WebResourceResponse publicJson(String path){HttpURLConnection c=null;try{c=(HttpURLConnection)new URL(OfflineWorkspacePolicy.PUBLIC+path).openConnection();c.setConnectTimeout(10000);c.setReadTimeout(15000);c.setInstanceFollowRedirects(false);c.setRequestProperty("Accept","application/json");if(c.getResponseCode()!=200)return null;String type=c.getContentType();if(type==null||!type.toLowerCase(Locale.ROOT).contains("json"))return null;final int limit=32*1024*1024;if(c.getContentLengthLong()>limit)return null;try(InputStream in=c.getInputStream();ByteArrayOutputStream out=new ByteArrayOutputStream()){byte[] b=new byte[16384];int n;while((n=in.read(b))!=-1){if(out.size()+n>limit)return null;out.write(b,0,n);}return response(path,200,"OK",new ByteArrayInputStream(out.toByteArray()));}}catch(Exception ignored){return null;}finally{if(c!=null)c.disconnect();}}
    private static WebResourceResponse response(String path,int status,String reason,InputStream in){Map<String,String> h=new HashMap<>();h.put("X-Content-Type-Options","nosniff");h.put("Content-Security-Policy",CSP);h.put("Referrer-Policy","no-referrer");String mime=OfflineWorkspacePolicy.mime(path);return new WebResourceResponse(mime,mime.startsWith("text/")||mime.equals("application/javascript")||mime.equals("application/json")?"UTF-8":null,status,reason,h,in);}
    private static WebResourceResponse error(int status,String reason){return response("error.txt",status,reason,new ByteArrayInputStream(new byte[0]));}
    private void leave(){new AlertDialog.Builder(this).setTitle("Return to offline hub?").setMessage("Stop safely before leaving this map. Active GPS guidance will end; saved maps and routes remain.").setNegativeButton("Stay",null).setPositiveButton("Return",(d,w)->finish()).show();}
    @Override public void onBackPressed(){leave();}
    private void refreshConnection(){
        final boolean online=OfflineHubActivity.online(this);
        if(connectionNote!=null)connectionNote.setText(downloadMode?(online?"Connected · map downloads available":"Offline · saved maps remain available"):(online?"Connected · saved maps and GPS available":"Offline · saved maps and GPS available"));
        if(web!=null && web.getUrl()!=null && OfflineWorkspacePolicy.localPath(web.getUrl())!=null){
            // Constant script, validated connectivity only; no reload or automatic handoff.
            web.evaluateJavascript("if(window.AndroidOfflineWorkspace)window.AndroidOfflineWorkspace.reportConnection("+online+");",null);
        }
    }
    private void watchConnection(){
        ConnectivityManager cm=getSystemService(ConnectivityManager.class);
        if(cm==null||callback!=null)return;
        callback=new ConnectivityManager.NetworkCallback(){
            @Override public void onCapabilitiesChanged(Network n,NetworkCapabilities c){runOnUiThread(()->{if(callback==this)refreshConnection();});}
            @Override public void onLost(Network n){runOnUiThread(()->{if(callback==this)refreshConnection();});}
        };
        try{cm.registerDefaultNetworkCallback(callback);}catch(RuntimeException ignored){callback=null;}
    }
    private void stopWatch(){
        ConnectivityManager cm=getSystemService(ConnectivityManager.class);
        ConnectivityManager.NetworkCallback current=callback;callback=null;
        if(cm!=null&&current!=null)try{cm.unregisterNetworkCallback(current);}catch(RuntimeException ignored){}
    }
    @Override protected void onResume(){super.onResume();foreground=true;if(web!=null){web.onResume();if(web.getUrl()!=null&&OfflineWorkspacePolicy.localPath(web.getUrl())!=null)web.evaluateJavascript("window.dispatchEvent(new Event('marauder-native-resume'));",null);}watchConnection();refreshConnection();}
    @Override protected void onSaveInstanceState(Bundle state){super.onSaveInstanceState(state);if(web!=null&&!downloadMode){String review=OfflineWorkspacePolicy.savedRouteReview(web.getUrl());if(review!=null)state.putString("savedRouteReview",review);}}
    @Override protected void onPause(){foreground=false;stopWatch();routeJobs.clear();routeExecutor.getQueue().clear();if(web!=null){if(OfflineWorkspacePolicy.localPath(web.getUrl())!=null)web.evaluateJavascript("window.dispatchEvent(new Event('marauder-native-pause'));",null);web.onPause();}super.onPause();}
    @Override protected void onDestroy(){closeRouteChannel();routeExecutor.shutdownNow();finishGeo(false);if(web!=null){web.stopLoading();web.destroy();web=null;}super.onDestroy();}
}
