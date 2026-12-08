package com.maraudersmap.navigation;
import java.net.URI;
import java.util.HashMap;
import java.util.Map;
/** External input is untrusted. Only a destination is accepted, never a command. */
final class Handoff {
    static RouteInput parse(String raw) {
        if(raw==null||raw.length()>256) throw new IllegalArgumentException("Invalid destination link");
        URI u=URI.create(raw);
        if(!"maraudersmap".equals(u.getScheme())||!"drive".equals(u.getHost())||u.getPort()!=-1||u.getRawUserInfo()!=null||!"/".equals(u.getRawPath())||u.getRawFragment()!=null) throw new IllegalArgumentException("Invalid destination link");
        String q=u.getRawQuery(); if(q==null)throw new IllegalArgumentException("Missing destination");
        Map<String,String> values=new HashMap<>();
        for(String part:q.split("&",-1)) {String[] pair=part.split("=",-1);if(pair.length!=2||(!pair[0].equals("lat")&&!pair[0].equals("lon"))||!pair[1].matches("-?[0-9]{1,3}(\\.[0-9]{1,8})?")||values.put(pair[0],pair[1])!=null) throw new IllegalArgumentException("Invalid destination link");}
        if(values.size()!=2)throw new IllegalArgumentException("Missing destination");
        return RouteInput.parse(values.get("lat"),values.get("lon"));
    }
}
