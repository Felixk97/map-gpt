package com.maraudersmap.navigation;

import java.net.URI;
import java.util.Locale;
import java.util.Arrays;
import java.util.List;

/** The APK-owned workspace never serves private files or forwards provider credentials. */
final class OfflineWorkspacePolicy {
    static final String HOST="appassets.androidplatform.net", PREFIX="/maps/", BASE="https://"+HOST+PREFIX;
    static final String PUBLIC="https://jalantuju.netlify.app/";
    static final List<String> PAGES=Arrays.asList("offline-area.html","offline-nav.html","offline-vector.html","offline-rail.html","offline-search.html","offline.html","stations.html","emergency.html");
    static String localPath(String value){
        try {
            URI u=URI.create(value);String p=u.getRawPath();
            if(!"https".equals(u.getScheme())||!HOST.equals(u.getHost())||u.getPort()!=-1||u.getRawUserInfo()!=null||p==null||!p.startsWith(PREFIX))return null;
            p=p.substring(PREFIX.length());
            if(p.isEmpty()||!p.matches("[A-Za-z0-9_./-]{1,320}")||p.contains("..")||p.contains("//")||p.startsWith("/"))return null;
            if(PAGES.contains(p)||p.equals("app.webmanifest")||p.matches("(?:assets|data)/[A-Za-z0-9_./-]+"))return p;
        } catch(IllegalArgumentException ignored){} return null;
    }
    static boolean publicData(String path){return path!=null&&(path.equals("data/regions/catalog.json")||path.matches("data/grid(?:-detail)?/b[0-9]+-[0-9]+\\.json")||path.matches("data/regions/[a-z0-9][a-z0-9-]{0,63}/[a-f0-9]{64}/[a-z0-9][a-z0-9-]{0,63}\\.json"));}
    static boolean remoteAsset(String url){try{URI u=URI.create(url);if(!"https".equals(u.getScheme())||u.getRawUserInfo()!=null||u.getPort()!=-1)return false;String h=u.getHost(),p=u.getPath();return "tiles.openfreemap.org".equals(h)||("s3.amazonaws.com".equals(h)&&p!=null&&p.matches("/elevation-tiles-prod/terrarium/[0-9]+/[0-9]+/[0-9]+\\.png"));}catch(Exception e){return false;}}
    static boolean overpass(String url){try{URI u=URI.create(url);return "https".equals(u.getScheme())&&"overpass-api.de".equals(u.getHost())&&u.getPort()==-1&&u.getRawUserInfo()==null&&"/api/interpreter".equals(u.getRawPath())&&u.getRawQuery()==null;}catch(Exception e){return false;}}
    static boolean amapDownloadLink(String value){return (BASE+"amap-download.html").equals(value);}
    static final class OnlineReview {
        final RouteInput target; final String roads;
        OnlineReview(RouteInput target,String roads){this.target=target;this.roads=roads;}
        String description(){switch(roads){case "local":return "Local roads only";case "avoid-tolls":return "Highways allowed; avoid mapped tolls";case "tolls":return "Mapped toll roads allowed";default:return "Not available; review manually";}}
        String destinationLink(){return String.format(Locale.US,"maraudersmap://drive/?lat=%.8f&lon=%.8f",target.lat,target.lon);}
    }
    static OnlineReview onlineReview(String value){
        if(value==null||value.length()>320)throw new IllegalArgumentException("Invalid handoff");
        URI u=URI.create(value);
        if(!"https".equals(u.getScheme())||!HOST.equals(u.getHost())||u.getPort()!=-1||u.getRawUserInfo()!=null||!(PREFIX+"online-handoff.html").equals(u.getRawPath())||u.getRawFragment()!=null)throw new IllegalArgumentException("Invalid handoff");
        String q=u.getRawQuery();if(q==null)throw new IllegalArgumentException("Missing handoff");
        StringBuilder coordinates=new StringBuilder();String roads=null;
        for(String part:q.split("&",-1)){if(part.isEmpty())throw new IllegalArgumentException("Empty parameter");if(part.startsWith("roads=")){if(roads!=null)throw new IllegalArgumentException("Duplicate preference");roads=part.substring(6);if(!Arrays.asList("local","avoid-tolls","tolls","review").contains(roads))throw new IllegalArgumentException("Invalid preference");}else{if(coordinates.length()>0)coordinates.append('&');coordinates.append(part);}}
        RouteInput t=Handoff.parse("maraudersmap://drive/?"+coordinates);if(t.lat<0||t.lat>8||t.lon<99||t.lon>120)throw new IllegalArgumentException("Outside supported area");
        return new OnlineReview(t,roads==null?"review":roads);
    }
    // Restore a saved-route reference only. No active navigation or arbitrary WebView state.
    static String savedRouteReview(String url){
        if(url==null||url.length()>240)return null;
        String path=localPath(url);if(path==null)return null;
        URI u=URI.create(url);String q=u.getRawQuery(),f=u.getRawFragment();
        if(path.equals("offline-area.html")&&f==null&&q!=null&&q.matches("previewRoute=[A-Za-z0-9_-]{1,80}"))return BASE+path+"?"+q;
        if(path.equals("offline-nav.html")&&q==null&&f!=null&&f.matches("(?:open|parking)=[A-Za-z0-9_-]{1,80}"))return BASE+path+"#"+f;
        return null;
    }
    static String mime(String path){String p=path.toLowerCase(Locale.ROOT);if(p.endsWith(".mjs")||p.endsWith(".js"))return "application/javascript";if(p.endsWith(".html"))return "text/html";if(p.endsWith(".css"))return "text/css";if(p.endsWith(".json")||p.endsWith(".webmanifest"))return "application/json";if(p.endsWith(".png"))return "image/png";if(p.endsWith(".svg"))return "image/svg+xml";if(p.endsWith(".jpg")||p.endsWith(".jpeg"))return "image/jpeg";if(p.endsWith(".webp"))return "image/webp";if(p.endsWith(".woff2"))return "font/woff2";return "application/octet-stream";}
    static String entry(boolean routes,boolean download,RouteInput target){String path=routes?"offline-nav.html":"offline-area.html";String q=download?"?custom=1&apkDownload=1":target!=null&&!routes?"?select=1&lat="+target.lat+"&lon="+target.lon:"";return BASE+path+q;}
}
