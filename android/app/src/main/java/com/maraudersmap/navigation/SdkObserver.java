package com.maraudersmap.navigation;
import android.content.Context;
import com.amap.api.navi.AMapNavi;
import com.amap.api.navi.AMapNaviListener;
import com.amap.api.navi.INaviInfoCallback;
import java.lang.reflect.*;
/** Observe the SDK-owned navigation UI, never replace its lane or junction rendering. */
final class SdkObserver {
    final NavEvidence evidence=new NavEvidence();
    private AMapNavi engine; private AMapNaviListener listener; private boolean closed;
    private static Object objectMethod(Object proxy,Method m,Object[] args){switch(m.getName()){case "equals":return proxy==args[0];case "hashCode":return System.identityHashCode(proxy);case "toString":return "Marauders SDK observer";default:return null;}}
    INaviInfoCallback callback(Context context){
        Context app=context.getApplicationContext();
        return (INaviInfoCallback)Proxy.newProxyInstance(INaviInfoCallback.class.getClassLoader(),new Class<?>[]{INaviInfoCallback.class},(proxy,m,args)->{
            if(m.getDeclaringClass()==Object.class)return objectMethod(proxy,m,args);
            evidence.event(m.getName(),args);
            if(m.getName().equals("onStartNavi"))attach(app);
            return null; // Keep SDK default views and voice.
        });
    }
    private synchronized void attach(Context app){
        if(closed||listener!=null)return;
        try{
            engine=AMapNavi.getInstance(app);
            listener=(AMapNaviListener)Proxy.newProxyInstance(AMapNaviListener.class.getClassLoader(),new Class<?>[]{AMapNaviListener.class},(proxy,m,args)->{
                if(m.getDeclaringClass()==Object.class)return objectMethod(proxy,m,args);
                // Component callback is authoritative for route/start/voice, avoid duplicate counts.
                String n=m.getName();if(n.equals("showLaneInfo")||n.equals("showCross")||n.equals("showModeCross")||n.equals("updateCameraInfo")||n.equals("onArriveDestination"))evidence.event(n,args);
                return null;
            });
            engine.addAMapNaviListener(listener);evidence.attached();
        }catch(RuntimeException|LinkageError ex){detach();}
    }
    private void detach(){try{if(engine!=null&&listener!=null)engine.removeAMapNaviListener(listener);}catch(RuntimeException|LinkageError ignored){}finally{engine=null;listener=null;}}
    synchronized void close(){closed=true;evidence.close();detach();}
}
