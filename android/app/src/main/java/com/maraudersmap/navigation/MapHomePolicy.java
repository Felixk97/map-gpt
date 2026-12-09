package com.maraudersmap.navigation;
import java.net.URI;
/** Only the project's exact HTTPS origin may navigate inside the map window. */
final class MapHomePolicy {
    static final String HOST="jalantuju.netlify.app", HOME="https://"+HOST+"/";
    private MapHomePolicy(){}
    static String localFile(String value){
        if(value==null)return null;
        try {
            URI u=URI.create(value);String p=u.getRawPath();
            if(!"https".equals(u.getScheme())||!HOST.equals(u.getHost())||u.getPort()!=-1||u.getRawUserInfo()!=null||p==null)return null;
            if(p.equals("/")||p.equals("/index.html"))return "index.html";
            if(p.equals("/app.webmanifest"))return "app.webmanifest";
            if(!p.matches("/(?:assets|data)/[A-Za-z0-9_./-]{1,320}")||p.contains("..")||p.contains("//"))return null;
            return p.substring(1);
        }catch(IllegalArgumentException e){return null;}
    }
    static boolean locationOrigin(String value){return ("https://"+HOST).equals(value)||HOME.equals(value);}
    static boolean locationRequest(String value){return (HOME+"__android_location_permission").equals(value);}
    static boolean homePage(String value){return "index.html".equals(localFile(value));}
    static boolean manualOffline(String value){
        try{URI u=URI.create(value);return HOST.equals(u.getHost())&&u.getPath()!=null&&(u.getPath().matches("/offline(?:-[a-z]+)?\\.html")||"/amap-preview.html".equals(u.getPath()));}catch(RuntimeException e){return false;}
    }
}
