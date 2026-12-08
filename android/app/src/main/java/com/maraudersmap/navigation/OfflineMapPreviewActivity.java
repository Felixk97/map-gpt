package com.maraudersmap.navigation;
import android.app.Activity;
import android.os.Bundle;
import android.widget.*;
import com.amap.api.maps.*;
import com.amap.api.maps.model.*;
/** Native visual coverage check, not a navigator or a proof of cached coverage. */
public final class OfflineMapPreviewActivity extends Activity {
    private MapView view; private AMap map; private TextView connection;
    @Override protected void onCreate(Bundle b){super.onCreate(b);
        LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);setContentView(root);
        if(android.os.Build.VERSION.SDK_INT>=30)root.setOnApplyWindowInsetsListener((v,i)->{android.graphics.Insets bars=i.getInsets(android.view.WindowInsets.Type.systemBars());v.setPadding(bars.left,bars.top,bars.right,bars.bottom);return i;});
        TextView label=new TextView(this);label.setText("Amap 3D coverage check · not navigation\nDisconnect internet to test downloaded coverage. Blank areas are not proof of a routing error.");root.addView(label);connection=new TextView(this);root.addView(connection);refreshCoverageNote();
        Button back=new Button(this);back.setText("Back to offline maps");back.setOnClickListener(v->finish());root.addView(back);
        try{
            // Explicit consent and country configuration were performed by the non-exported hub.
            // Reapply after process recreation; never start GPS here.
            MapsInitializer.updatePrivacyShow(getApplicationContext(),true,true);MapsInitializer.updatePrivacyAgree(getApplicationContext(),true);
            MapsInitializer.class.getMethod("updateCountryCode",String.class).invoke(null,"MY");
            AMapOptions opts=new AMapOptions();opts.camera(new CameraPosition(new LatLng(3.1579,101.713),17f,40f,0f));
            view=new MapView(this,opts);view.onCreate(b==null?null:b.getBundle("map"));root.addView(view,new LinearLayout.LayoutParams(-1,0,1f));map=view.getMap();
            map.getUiSettings().setCompassEnabled(true);map.getUiSettings().setZoomControlsEnabled(true);
            Button tilt=new Button(this);tilt.setText("2D / 3D perspective");tilt.setOnClickListener(v->{try{CameraPosition p=map.getCameraPosition();map.moveCamera(CameraUpdateFactory.newCameraPosition(new CameraPosition(p.target,p.zoom,p.tilt>0?0:40,p.bearing)));}catch(RuntimeException e){label.setText("Camera unavailable. Return to offline maps.");}});root.addView(tilt);
        }catch(Exception|LinkageError e){label.setText("Native map unavailable. Return to local offline maps. SDK compatibility and Malaysian coverage not verified.");}
    }
    private void refreshCoverageNote(){if(connection!=null)connection.setText(OfflineHubActivity.online(this)?"Internet validated · not an offline coverage test":"No validated internet · inspect streets/buildings visually; offline entitlement not confirmed");}
    @Override protected void onResume(){super.onResume();refreshCoverageNote();if(view!=null)try{view.onResume();}catch(RuntimeException ignored){}}
    @Override protected void onPause(){if(view!=null)try{view.onPause();}catch(RuntimeException ignored){}super.onPause();}
    @Override protected void onSaveInstanceState(Bundle b){super.onSaveInstanceState(b);if(view!=null)try{Bundle state=new Bundle();view.onSaveInstanceState(state);b.putBundle("map",state);}catch(RuntimeException ignored){}}
    @Override protected void onDestroy(){if(view!=null)try{view.onDestroy();}catch(RuntimeException ignored){}view=null;map=null;super.onDestroy();}
}
