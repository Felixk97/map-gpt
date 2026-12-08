package com.maraudersmap.navigation;
import android.app.Activity;
import android.os.Bundle;
import android.widget.*;
import android.content.pm.PackageManager;
import android.Manifest;
import android.net.ConnectivityManager;
import android.net.NetworkCapabilities;
import com.amap.api.navi.*;
import com.amap.api.navi.model.NaviPoi;
import com.amap.api.maps.model.LatLng;
import com.amap.api.navi.enums.PathPlanningStrategy;
import java.lang.reflect.Proxy;
import java.util.Collections;
/** Isolated, foreground-only provider simulation. Never starts real GPS navigation. */
public final class SimulationActivity extends Activity {
    private AMapNavi engine; private AMapNaviView view; private AMapNaviListener listener;
    private TextView status; private Button start; private boolean ready,requested,closed,started;
    private final NavEvidence evidence=new NavEvidence();
    @Override public void onCreate(Bundle b){super.onCreate(b);
        LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);root.setPadding(12,24,12,12);
        status=new TextView(this);status.setText("SIMULATION ONLY · KL Sentral to KLCC. Not for real driving.");root.addView(status);
        start=new Button(this);start.setText("Start simulated navigation");start.setEnabled(false);root.addView(start);
        Button exit=new Button(this);exit.setText("Stop and exit");root.addView(exit);exit.setOnClickListener(v->finish());
        setContentView(root);
        if(b!=null||!getIntent().getBooleanExtra("approved",false)||checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)!=PackageManager.PERMISSION_GRANTED||!online()){status.setText("Simulation unavailable. Return to the launcher and approve a new test.");return;}
        try{
            if(!SdkCountry.supportsMalaysia()){status.setText("Simulation unavailable: this SDK does not support explicit Malaysia selection.");return;}
            NaviSetting.updatePrivacyShow(getApplicationContext(),true,true);NaviSetting.updatePrivacyAgree(getApplicationContext(),true);
            if(!SdkCountry.selectMalaysia()){status.setText("Simulation unavailable: Malaysia selection failed.");return;}
            engine=AMapNavi.getInstance(getApplicationContext());
            listener=(AMapNaviListener)Proxy.newProxyInstance(AMapNaviListener.class.getClassLoader(),new Class<?>[]{AMapNaviListener.class},(p,m,a)->{
                if(m.getDeclaringClass()==Object.class){if(m.getName().equals("equals"))return p==a[0];if(m.getName().equals("hashCode"))return System.identityHashCode(p);return "Simulation observer";}
                String name=m.getName();evidence.event(name,a);if(name.equals("onCalculateRouteSuccess")||name.equals("onCalculateRouteFailure")||name.equals("onInitNaviFailure")||name.equals("onEndEmulatorNavi"))runOnUiThread(()->update(name));return null;
            });engine.addAMapNaviListener(listener);evidence.attached();
            AMapNaviViewOptions opts=new AMapNaviViewOptions();opts.setLaneInfoShow(true);opts.setRealCrossDisplayShow(true);opts.setModeCrossDisplayShow(true);opts.setTilt(55);
            view=new AMapNaviView(this,opts);root.addView(view,new LinearLayout.LayoutParams(-1,0,1));view.onCreate(null);
            start.setOnClickListener(v->{if(closed||!ready||started||!online())return;ready=false;start.setEnabled(false);try{engine.setEmulatorNaviSpeed(40);started=engine.startNavi(2);status.setText(started?"SIMULATION ONLY · Virtual vehicle in motion":"Simulation could not start. Exit and retry.");}catch(RuntimeException|LinkageError e){status.setText("Simulation could not start. Exit and retry.");}});
            requested=true;
            boolean accepted=engine.calculateDriveRoute(new NaviPoi("KL Sentral",new LatLng(3.1340,101.6863),null),new NaviPoi("KLCC",new LatLng(3.1579,101.7130),null),Collections.emptyList(),PathPlanningStrategy.DRIVING_MULTIPLE_ROUTES_DEFAULT);
            if(!accepted){requested=false;ready=false;start.setEnabled(false);status.setText("Sample route request rejected. Exit and retry.");}
        }catch(Exception|LinkageError e){status.setText("SDK simulation unavailable. Exit and check SDK access.");cleanup();}
    }
    private boolean online(){ConnectivityManager c=getSystemService(ConnectivityManager.class);NetworkCapabilities n=c==null?null:c.getNetworkCapabilities(c.getActiveNetwork());return n!=null&&n.hasCapability(NetworkCapabilities.NET_CAPABILITY_VALIDATED);}
    private void update(String name){if(closed)return;if(name.equals("onCalculateRouteSuccess")&&requested&&!started){ready=true;start.setEnabled(true);status.setText("SIMULATION ONLY · Sample route ready. Start when stationary.");}else if(name.equals("onEndEmulatorNavi")){ready=false;requested=false;start.setEnabled(false);status.setText("Simulation finished. "+evidence.summary());}else if(!name.equals("onCalculateRouteSuccess")){ready=false;requested=false;start.setEnabled(false);status.setText("Simulation route failed. "+evidence.summary());}}
    @Override protected void onResume(){super.onResume();if(view!=null&&!closed)view.onResume();}
    @Override protected void onPause(){if(view!=null&&!closed)view.onPause();cleanup();super.onPause();if(!isFinishing())finish();}
    @Override protected void onDestroy(){cleanup();super.onDestroy();}
    private void cleanup(){if(closed)return;closed=true;evidence.close();if(engine!=null){try{if(listener!=null)engine.removeAMapNaviListener(listener);}catch(RuntimeException|LinkageError ignored){}try{engine.stopNavi();}catch(RuntimeException|LinkageError ignored){}try{engine.stopGPS();}catch(RuntimeException|LinkageError ignored){}}try{if(view!=null)view.onDestroy();}catch(RuntimeException|LinkageError ignored){}try{if(engine!=null)AMapNavi.destroy();}catch(RuntimeException|LinkageError ignored){}view=null;engine=null;listener=null;}
}
