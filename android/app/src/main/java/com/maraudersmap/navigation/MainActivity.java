package com.maraudersmap.navigation;

import android.Manifest;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.net.ConnectivityManager;
import android.net.NetworkCapabilities;
import android.net.Uri;
import android.os.Bundle;
import android.view.View;
import android.widget.*;
import com.amap.api.navi.AmapNaviPage;
import com.amap.api.navi.AmapNaviParams;
import com.amap.api.navi.AmapNaviType;
import com.amap.api.navi.AmapPageType;
import com.amap.api.navi.NaviSetting;
import com.amap.api.maps.model.LatLng;
import com.amap.api.maps.model.Poi;

public final class MainActivity extends Activity {
    private static final int LOCATION=136;
    private static final String WEB="https://jalantuju.netlify.app/";
    private static final String PRIVACY="https://mapsplatform.opnavi.com/api/policies/privacy";
    private TextView status;
    private EditText latitude,longitude;
    private RouteInput pending, fallbackTarget, observedTarget;
    private long fallbackReviewTime;
    private Button fallback;
    private boolean awaitingPermission, launching, consentOpen;
    private boolean pendingSimulation, leftLauncher; private ConnectivityManager.NetworkCallback networkCallback; private TextView connectionText; private TextView evidenceText; private CheckBox voice, traffic, junctions; private SdkObserver observer;
    @Override public void onCreate(Bundle b) {
        super.onCreate(b);
        ScrollView scroll=new ScrollView(this); scroll.setFillViewport(true);
        LinearLayout body=new LinearLayout(this); body.setOrientation(LinearLayout.VERTICAL); body.setPadding(dp(22),dp(30),dp(22),dp(24));
        if (android.os.Build.VERSION.SDK_INT>=30) body.setOnApplyWindowInsetsListener((v,insets)->{
            android.graphics.Insets bars=insets.getInsets(android.view.WindowInsets.Type.systemBars());
            v.setPadding(dp(22)+bars.left,dp(24)+bars.top,dp(22)+bars.right,dp(24)+bars.bottom); return insets; });
        scroll.addView(body); setContentView(scroll);
        TextView title=text("MARAUDER’S MAP",26); title.setTextColor(Color.rgb(22,44,76)); body.addView(title);
        body.addView(text("Malaysia · "+installedVersion()+"Android navigation trial",14));
        status=text("Native navigation requires internet, consent and precise location.",15); body.addView(status);connectionText=text("Checking connection…",14);body.addView(connectionText);
        fallback=new Button(this);fallback.setAllCaps(false);fallback.setMinHeight(dp(48));fallback.setVisibility(View.GONE);body.addView(fallback);
        fallback.setOnClickListener(v->{
            if(launching||awaitingPermission||consentOpen)return;
            if(expireFallback())return;
            final RouteInput target=fallbackTarget;
            final long reviewTime=fallbackReviewTime;
            new AlertDialog.Builder(this).setTitle("Open saved maps?")
                .setMessage("Only continue when safely stopped. "+(target==null?"Choose a destination in your downloaded maps.":"Last requested destination: "+target.lat+", "+target.lon+". Confirm it is still correct; changes inside the SDK are not tracked.")+" Check downloaded coverage and plan a new local route. GPS will not start automatically.")
                .setNeutralButton("Dismiss review",(d,w)->hideFallback())
                .setNegativeButton("Stay",null).setPositiveButton("Open saved maps",(d,w)->{if(expireFallback()||fallbackReviewTime!=reviewTime||fallbackTarget!=target)return;openOfflineWorkspace(target);}).show();
        });
        button(body,"Plan a driving route",v->requestLaunch(null));
        body.addView(text("Optional destination coordinates (decimal degrees)",14));
        latitude=field("Latitude",body); longitude=field("Longitude",body);
        button(body,"Use destination coordinates",v->{try {requestLaunch(RouteInput.parse(latitude.getText().toString(),longitude.getText().toString()));}catch(IllegalArgumentException e){status.setText("Enter valid latitude and longitude.");}});
        button(body,"Plan offline with entered destination",v->{if(launching||awaitingPermission||consentOpen)return;try{RouteInput t=RouteInput.parse(latitude.getText().toString(),longitude.getText().toString());if(t.lat<0||t.lat>8||t.lon<99||t.lon>120)throw new IllegalArgumentException("Outside local coverage");new AlertDialog.Builder(this).setTitle("Plan offline route?").setMessage("Use the coordinates shown here, not an assumed last SDK destination. Stop safely and end any active navigation first. The offline planner checks downloaded coverage and requires a new route.").setNegativeButton("Cancel",null).setPositiveButton("Open local planner",(d,w)->openOfflineWorkspace(t)).show();}catch(IllegalArgumentException e){status.setText("Enter a destination within supported Malaysian map bounds.");}});
        button(body,"Fill KL Sentral sample",v->{latitude.setText("3.1340");longitude.setText("101.6863");status.setText("Sample only. Check the destination and route before starting.");});
        voice=option(body,"Voice guidance",true); traffic=option(body,"Traffic display",true); junctions=option(body,"Junction enlargement",true);
        button(body,"Open existing web map",v->open(WEB));
        button(body,"Offline maps & downloads",v->openOfflineHub(null));
        evidenceText=text("No native navigation session observed yet.",14);body.addView(evidenceText);
        button(body,"Refresh connection status",v->connectionStatus());
        button(body,"SDK driving simulation (online sample)",v->requestLaunch(null,true));
        button(body,"Offline diagnostic rehearsal (no GPS or API)",v->{NavEvidence demo=new NavEvidence();demo.attached();demo.event("onStartNavi",new Object[]{2});demo.event("showLaneInfo",new Object[]{new Object()});demo.event("showCross",new Object[]{new Object()});demo.close();new AlertDialog.Builder(this).setTitle("Synthetic callback rehearsal only").setMessage(demo.summary()+"\nNot a live SDK simulation or actual road data.").setPositiveButton("Close",null).show();});
        button(body,"Amap platform privacy policy",v->open(PRIVACY));
        button(body,"Amap SDK privacy policy",v->open("https://developer.amap.com/pages/privacy/"));
        body.addView(text("This trial opens the SDK's route preview. Lane guidance and junction images depend on Amap coverage. Offline maps & downloads combines entry points for native Amap packages and existing browser maps. The new app-local offline workspace uses separate storage. Existing browser maps remain accessible from the hub.",14));
        if(b!=null) {latitude.setText(b.getString("lat",""));longitude.setText(b.getString("lon",""));voice.setChecked(b.getBoolean("voice",true));traffic.setChecked(b.getBoolean("traffic",true));junctions.setChecked(b.getBoolean("junctions",true));}
        else acceptIntent(getIntent());
        if(b!=null&&b.getBoolean("reviewInterrupted",false)){
            long saved=b.getLong("reviewTime",0),now=System.currentTimeMillis();
            RouteInput restored=RecoveryReview.restore(b.getDouble("reviewLat",Double.NaN),b.getDouble("reviewLon",Double.NaN),saved,now);
            if(restored!=null||RecoveryReview.generic(b.getBoolean("reviewGeneric",false),saved,now)){
                showFallback(restored,restored!=null?"Previous destination restored after Android recreated the launcher. Navigation status is unknown.":"Previous navigation was interrupted. Choose a destination in saved maps; the SDK destination is not known.");fallbackReviewTime=saved;
            }
        }
    }
    @Override protected void onSaveInstanceState(Bundle b){super.onSaveInstanceState(b); b.putString("lat",latitude.getText().toString());b.putString("lon",longitude.getText().toString());b.putBoolean("voice",voice.isChecked());b.putBoolean("traffic",traffic.isChecked());b.putBoolean("junctions",junctions.isChecked());
        // A destination-only review, never a restored active navigation session.
        long now=System.currentTimeMillis();boolean previous=RecoveryReview.fresh(fallbackReviewTime,now);
        boolean interrupted=launching&&observer!=null&&observer.evidence.canReviewDestination();
        if(previous||interrupted){RouteInput review=OfflinePolicy.localTarget(previous?fallbackTarget:observedTarget);b.putBoolean("reviewInterrupted",true);b.putBoolean("reviewGeneric",review==null);if(review!=null){b.putDouble("reviewLat",review.lat);b.putDouble("reviewLon",review.lon);}b.putLong("reviewTime",previous?fallbackReviewTime:now);}
    }
    @Override protected void onResume(){super.onResume();if(launching&&leftLauncher){finishObservation(true);launching=false;leftLauncher=false;}expireFallback();connectionStatus();watchConnection();}
    @Override protected void onPause(){unwatchConnection();super.onPause();}
    @Override protected void onStop(){super.onStop();if(launching)leftLauncher=true;}
    private void watchConnection(){if(networkCallback!=null)return;ConnectivityManager cm=getSystemService(ConnectivityManager.class);if(cm==null)return;networkCallback=new ConnectivityManager.NetworkCallback(){@Override public void onCapabilitiesChanged(android.net.Network n,NetworkCapabilities c){runOnUiThread(()->connectionStatus());}@Override public void onLost(android.net.Network n){runOnUiThread(()->connectionStatus());}};try{cm.registerDefaultNetworkCallback(networkCallback);}catch(RuntimeException e){networkCallback=null;}}
    private void unwatchConnection(){ConnectivityManager cm=getSystemService(ConnectivityManager.class);if(cm!=null&&networkCallback!=null)try{cm.unregisterNetworkCallback(networkCallback);}catch(RuntimeException ignored){}networkCallback=null;}
    @Override protected void onDestroy(){finishObservation(false);super.onDestroy();}
    @Override protected void onNewIntent(Intent intent){super.onNewIntent(intent);setIntent(intent);acceptIntent(intent);}
    private void acceptIntent(Intent intent){if(intent==null||!Intent.ACTION_VIEW.equals(intent.getAction()))return;if(launching||awaitingPermission||consentOpen){status.setText("Destination not changed during a pending navigation request.");return;}try{RouteInput target=Handoff.parse(intent.getDataString());hideFallback();latitude.setText(Double.toString(target.lat));longitude.setText(Double.toString(target.lon));status.setText("Destination received. Verify coordinates, route and toll preference before starting.");}catch(IllegalArgumentException e){status.setText("Invalid destination link ignored.");}}
    private String installedVersion(){
        try{String name=getPackageManager().getPackageInfo(getPackageName(),0).versionName;return name==null||name.trim().isEmpty()?"":name+" · ";}
        catch(PackageManager.NameNotFoundException e){return "";}
    }
    private void finishObservation(boolean offerFallback){
        if(observer!=null){
            observer.close();if(evidenceText!=null)evidenceText.setText(observer.evidence.summary());
            if(offerFallback&&observer.evidence.planFailedBeforeStart())showFallback(observedTarget,"Online route planning did not complete.");
            else if(offerFallback&&observer.evidence.interruptedDriving(online()))showFallback(observedTarget,"Online journey may have been interrupted. Review your destination before planning locally.");
            else if(offerFallback&&observer.evidence.unfinishedDriving())showFallback(observedTarget,OfflinePolicy.localTarget(observedTarget)!=null?"Previous driving session ended without a recorded arrival. Review the last requested destination if needed.":"Previous driving session ended without a recorded arrival. Choose a destination in saved maps; the SDK destination is not known.");
            observer=null;
        }
        observedTarget=null;
    }
    private boolean expireFallback(){
        if(fallbackReviewTime==0||RecoveryReview.fresh(fallbackReviewTime,System.currentTimeMillis()))return false;
        hideFallback();status.setText("Previous destination review expired. Choose a destination again or open Offline maps & downloads.");return true;
    }
    private void hideFallback(){fallbackTarget=null;fallbackReviewTime=0;if(fallback!=null)fallback.setVisibility(View.GONE);}
    private void showFallback(RouteInput target,String reason){
        fallbackTarget=OfflinePolicy.localTarget(target);fallbackReviewTime=System.currentTimeMillis();
        status.setText(reason+" Your downloaded maps are still available.");
        fallback.setText(fallbackTarget==null?"Open saved maps":"Review previous destination in saved maps");
        fallback.setVisibility(View.VISIBLE);
    }
    private void connectionStatus(){if(connectionText!=null)connectionText.setText(online()?"Online · Native route planning available after consent and precise location.":"Offline · App-local map planner available. Download maps in this app first.");}
    private CheckBox option(LinearLayout body,String title,boolean checked){CheckBox c=new CheckBox(this);c.setText(title);c.setChecked(checked);c.setMinHeight(dp(48));body.addView(c);return c;}
    private int dp(int n){return Math.round(n*getResources().getDisplayMetrics().density);}
    private TextView text(String s,int sp){TextView t=new TextView(this);t.setText(s);t.setTextSize(sp);t.setTextColor(Color.rgb(40,54,72));t.setPadding(0,dp(8),0,dp(8));return t;}
    private void button(LinearLayout b,String title,View.OnClickListener l){Button x=new Button(this);x.setText(title);x.setAllCaps(false);x.setMinHeight(dp(48));x.setOnClickListener(l);b.addView(x,new LinearLayout.LayoutParams(-1,-2));}
    private EditText field(String hint,LinearLayout b){EditText e=new EditText(this);e.setHint(hint);e.setSingleLine(true);e.setInputType(android.text.InputType.TYPE_CLASS_NUMBER|android.text.InputType.TYPE_NUMBER_FLAG_DECIMAL|android.text.InputType.TYPE_NUMBER_FLAG_SIGNED);b.addView(e,new LinearLayout.LayoutParams(-1,-2));return e;}
    private void open(String url){try{startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse(url)));}catch(Exception e){status.setText("No browser available.");}}
    private void openOfflineHub(RouteInput target){Intent i=new Intent(this,OfflineHubActivity.class);if(target!=null){i.putExtra("lat",target.lat);i.putExtra("lon",target.lon);}try{startActivity(i);}catch(RuntimeException e){status.setText("Offline map hub unavailable. Open your existing web map.");}}
    private void openOfflineWorkspace(RouteInput target){Intent i=new Intent(this,OfflineWorkspaceActivity.class);if(target!=null){i.putExtra("lat",target.lat);i.putExtra("lon",target.lon);}try{startActivity(i);}catch(RuntimeException e){openOfflineHub(target);}}
    private boolean online(){ConnectivityManager cm=getSystemService(ConnectivityManager.class);NetworkCapabilities n=cm==null?null:cm.getNetworkCapabilities(cm.getActiveNetwork());return n!=null&&n.hasCapability(NetworkCapabilities.NET_CAPABILITY_VALIDATED);}
    private boolean precise(){return checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)==PackageManager.PERMISSION_GRANTED;}
    private void requestLaunch(RouteInput target){requestLaunch(target,false);}
    private void requestLaunch(RouteInput target,boolean simulation){
        if(launching||awaitingPermission||consentOpen)return;
        hideFallback();
        if(OfflinePolicy.choose(online(),false)==OfflinePolicy.Choice.LOCAL_BROWSER){if(simulation){status.setText("SDK simulation requires internet. Use the offline diagnostic rehearsal instead.");return;}openOfflineWorkspace(OfflinePolicy.localTarget(target));return;}
        try {
            Bundle m=getPackageManager().getApplicationInfo(getPackageName(),PackageManager.GET_META_DATA).metaData;
            String k=m==null?null:m.getString("com.amap.api.v2.apikey");
            if(!OfflinePolicy.validKey(k)){if(simulation)status.setText("A real Android API key is required. Debug builds support local maps only.");else showFallback(target,"A real Android API key is required. Debug builds support local maps only.");return;}
        }catch(Exception e){if(simulation)status.setText("Cannot read SDK configuration.");else showFallback(target,"Cannot read SDK configuration.");return;}
        if(!SdkCountry.supportsMalaysia()){if(simulation)status.setText("Simulation unavailable: SDK Malaysia selection is unsupported.");else showFallback(target,"This SDK cannot select Malaysia. Use the saved-map planner.");return;}
        consentOpen=true;AlertDialog dialog=new AlertDialog.Builder(this).setTitle("Use Amap online navigation?")
            .setMessage("The Amap Navigation SDK may process precise location, route details, network and device information for routing and guidance. Read both Amap privacy links on the home screen before agreeing. Requests can consume API allowance. Start only while safely stopped.")
            .setNeutralButton("Read information",(d,w)->open(PRIVACY))
            .setNegativeButton("Cancel",null)
            .setPositiveButton("Agree and continue",(d,w)->{pending=target;pendingSimulation=simulation;if(!precise()){awaitingPermission=true;requestPermissions(new String[]{Manifest.permission.ACCESS_FINE_LOCATION,Manifest.permission.ACCESS_COARSE_LOCATION},LOCATION);}else launch();}).create();dialog.setOnDismissListener(d->consentOpen=false);dialog.show();
    }
    @Override public void onRequestPermissionsResult(int request,String[] permissions,int[] results){super.onRequestPermissionsResult(request,permissions,results);if(request!=LOCATION||!awaitingPermission)return;awaitingPermission=false;if(precise())launch();else{pending=null;pendingSimulation=false;status.setText("Precise location is required for native driving. Permission was not granted.");}}
    private void launch(){
        if(launching||!precise()){pending=null;pendingSimulation=false;status.setText("Check precise location permission.");return;}
        if(!online()){RouteInput target=pending;boolean simulation=pendingSimulation;pending=null;pendingSimulation=false;if(simulation){status.setText("Simulation requires internet. Reconnect to try again.");}else openOfflineWorkspace(OfflinePolicy.localTarget(target));return;}
        RouteInput target=pending;pending=null;boolean simulate=pendingSimulation;pendingSimulation=false;launching=true;leftLauncher=false;
        if(simulate){try{startActivity(new Intent(this,SimulationActivity.class).putExtra("approved",true));}catch(RuntimeException e){launching=false;status.setText("Simulation unavailable.");}return;}
        try{
            NaviSetting.updatePrivacyShow(getApplicationContext(),true,true);
            NaviSetting.updatePrivacyAgree(getApplicationContext(),true);
            if(!SdkCountry.selectMalaysia()){launching=false;showFallback(target,"This SDK does not support explicit Malaysia selection. Native routing is unavailable.");return;}
            Poi end=target==null?null:new Poi("Selected destination",new LatLng(target.lat,target.lon),null);
            AmapNaviParams p=new AmapNaviParams(null,null,end,AmapNaviType.DRIVER,AmapPageType.ROUTE);
            p.setUseInnerVoice(voice.isChecked());p.setShowCrossImage(junctions.isChecked());p.setTrafficEnabled(traffic.isChecked());p.setShowExitNaviDialog(true);
            p.setNeedDestroyDriveManagerInstanceWhenNaviExit(true);p.setCarDirectionMode(this,2);p.setScaleAutoChangeEnable(this,true);
            observedTarget=target;observer=new SdkObserver();
            AmapNaviPage.getInstance().showRouteActivity(this,p,observer.callback(this));
            status.setText("Native route planner requested.");
        }catch(Exception|LinkageError e){finishObservation(false);launching=false;showFallback(target,"Native navigation could not open.");}
    }
}
