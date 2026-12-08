package com.maraudersmap.navigation;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.ConnectivityManager;
import android.net.NetworkCapabilities;
import android.net.Uri;
import android.os.Bundle;
import android.view.View;
import android.widget.*;
import com.amap.api.maps.MapsInitializer;

/** Common management entry. Provider files are never read, copied or combined. */
public final class OfflineHubActivity extends Activity {
    private TextView status, connection;
    private Button downloads;
    private boolean dialogOpen;
    private ConnectivityManager.NetworkCallback callback;
    static boolean online(Activity a){ConnectivityManager cm=a.getSystemService(ConnectivityManager.class);NetworkCapabilities c=cm==null?null:cm.getNetworkCapabilities(cm.getActiveNetwork());return c!=null&&c.hasCapability(NetworkCapabilities.NET_CAPABILITY_VALIDATED);}
    private boolean configured(){try{Bundle b=getPackageManager().getApplicationInfo(getPackageName(),PackageManager.GET_META_DATA).metaData;return OfflinePolicy.validKey(b==null?null:b.getString("com.amap.api.v2.apikey"));}catch(Exception e){return false;}}
    @Override public void onCreate(Bundle b){super.onCreate(b);
        ScrollView scroll=new ScrollView(this); LinearLayout body=new LinearLayout(this);body.setOrientation(LinearLayout.VERTICAL);body.setPadding(dp(20),dp(24),dp(20),dp(24));scroll.addView(body);setContentView(scroll);
        if(android.os.Build.VERSION.SDK_INT>=30)body.setOnApplyWindowInsetsListener((v,insets)->{android.graphics.Insets bars=insets.getInsets(android.view.WindowInsets.Type.systemBars());v.setPadding(dp(20)+bars.left,dp(24)+bars.top,dp(20)+bars.right,dp(24)+bars.bottom);return insets;});
        label(body,"Offline maps",26);connection=label(body,"",14);
        label(body,"Marauder’s map · streets, routes, buildings and terrain",18);
        label(body,"App-local maps are separate from browser maps. Download maps inside the app; browser downloads are preserved.",14);
        if(getIntent().hasExtra("lat")&&getIntent().hasExtra("lon"))try{RouteInput r=new RouteInput(getIntent().getDoubleExtra("lat",Double.NaN),getIntent().getDoubleExtra("lon",Double.NaN));label(body,String.format(java.util.Locale.US,"Selected destination: %.6f, %.6f. The app-local planner checks for a saved road section at this destination.",r.lat,r.lon),14);}catch(IllegalArgumentException ignored){}
        button(body,"Open app-local offline map",v->workspace(false,false));
        button(body,"Download maps · local then optional Amap",v->{if(!online(this)){status.setText("Reconnect to download data. Use app-local offline map to browse saved maps.");return;}new AlertDialog.Builder(this).setTitle("Download local map data?").setMessage("This opens the app-local map download workspace. Downloads may use mobile data. After a local regional package is saved, use Next: optional Amap city package in the same workflow. Elevation can be downloaded separately in the local map. The two formats remain separate.").setNegativeButton("Cancel",null).setPositiveButton("Continue",(d,w)->workspace(false,true)).show();});
        button(body,"App-local saved routes",v->workspace(true,false));
        label(body,"Existing browser maps (separate storage)",16);
        button(body,"Download / manage local maps in browser",v->open(OfflinePolicy.AREAS));
        button(body,"Plan offline route in browser",v->open(OfflinePolicy.AREAS+"?select=1"));
        button(body,"Open browser saved routes & GPS guidance",v->open(OfflinePolicy.ROUTES));
        label(body,"Amap · optional native map packages",18);
        label(body,"City packages are managed by Amap. Check for Malaysian cities in its catalogue. Offline routing and lane data are not verified. Download only with permission and sufficient data allowance.",14);
        downloads=button(body,"Amap download / city coverage",v->authorize(true));
        button(body,"Check native 3D map",v->authorize(false));
        status=label(body,"No Amap coverage check yet. Local maps remain available if already downloaded.",14);
        button(body,"Back",v->finish());
        if(b==null&&getIntent().getBooleanExtra("amapNext",false))authorize(true);
    }
    @Override protected void onResume(){super.onResume();refresh();watch();}
    @Override protected void onPause(){unwatch();super.onPause();}
    private void watch(){if(callback!=null)return;ConnectivityManager cm=getSystemService(ConnectivityManager.class);if(cm==null)return;callback=new ConnectivityManager.NetworkCallback(){@Override public void onCapabilitiesChanged(android.net.Network n,NetworkCapabilities c){runOnUiThread(()->{if(callback!=null)refresh();});}@Override public void onLost(android.net.Network n){runOnUiThread(()->{if(callback!=null)refresh();});}};try{cm.registerDefaultNetworkCallback(callback);}catch(RuntimeException e){callback=null;}}
    private void unwatch(){ConnectivityManager cm=getSystemService(ConnectivityManager.class);if(cm!=null&&callback!=null)try{cm.unregisterNetworkCallback(callback);}catch(RuntimeException ignored){}callback=null;}
    private void refresh(){boolean network=online(this);if(connection!=null)connection.setText(network?"Online · download before travelling":"Offline · use previously downloaded local maps");if(downloads!=null)downloads.setEnabled(network);}
    private void authorize(boolean download){
        if(dialogOpen)return;refresh();if(!configured()){status.setText("Amap SDK key not configured. Local maps remain available.");return;}
        if(download&&!online(this)){status.setText("Reconnect before opening the Amap city catalogue.");return;}
        dialogOpen=true;AlertDialog d=new AlertDialog.Builder(this).setTitle(download?"Open Amap city downloads?":"Open native 3D map check?")
            .setMessage("Amap may process device and network information and use API allowance. Its privacy policies apply. Map downloads may require additional authorization. For an offline rendering check, disconnect Wi-Fi and mobile data first. No route or GPS guidance will start.")
            .setNeutralButton("Privacy policy",(x,w)->open("https://mapsplatform.opnavi.com/api/policies/privacy"))
            .setNegativeButton("Cancel",null).setPositiveButton("Agree & open",(x,w)->launchAmap(download)).create();d.setOnDismissListener(x->dialogOpen=false);d.show();
    }
    private void launchAmap(boolean download){
        if(!OfflinePolicy.canOpenAmap(configured(),true,download,online(this))){status.setText("Amap unavailable. Use local maps.");return;}
        try{
            MapsInitializer.updatePrivacyShow(getApplicationContext(),true,true);
            MapsInitializer.updatePrivacyAgree(getApplicationContext(),true);
            // Global-specific API: fail closed if the installed SDK lacks MY selection.
            MapsInitializer.class.getMethod("updateCountryCode",String.class).invoke(null,"MY");
            Intent intent=new Intent();if(download)intent.setClassName(this,"com.amap.api.maps.offlinemap.OfflineMapActivity");else intent.setClass(this,OfflineMapPreviewActivity.class);
            startActivity(intent);status.setText(download?"Check city availability and downloaded status inside Amap. No coverage assumed.":"Native map requested. Offline coverage must be verified visually.");
        }catch(Exception|LinkageError e){status.setText("Amap map component unavailable or incompatible. Use local maps. No Amap coverage confirmed.");}
    }
    private void workspace(boolean routes,boolean download){Intent i=new Intent(this,OfflineWorkspaceActivity.class).putExtra("routes",routes).putExtra("download",download);if(getIntent().hasExtra("lat")&&getIntent().hasExtra("lon")){i.putExtra("lat",getIntent().getDoubleExtra("lat",Double.NaN));i.putExtra("lon",getIntent().getDoubleExtra("lon",Double.NaN));}try{startActivity(i);}catch(RuntimeException e){status.setText("App-local workspace unavailable. Browser maps remain accessible.");}}
    private void open(String url){try{startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse(url)));}catch(RuntimeException e){status.setText("Browser unavailable. Open Marauder’s Map in your usual browser when safely stopped.");}}
    private int dp(int n){return Math.round(n*getResources().getDisplayMetrics().density);}
    private TextView label(LinearLayout b,String s,int size){TextView t=new TextView(this);t.setText(s);t.setTextSize(size);t.setPadding(0,dp(8),0,dp(8));b.addView(t);return t;}
    private Button button(LinearLayout b,String s,View.OnClickListener l){Button t=new Button(this);t.setText(s);t.setAllCaps(false);t.setMinHeight(dp(48));t.setOnClickListener(l);b.addView(t,new LinearLayout.LayoutParams(-1,-2));return t;}
}
