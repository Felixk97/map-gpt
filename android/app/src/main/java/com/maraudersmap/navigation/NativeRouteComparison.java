package com.maraudersmap.navigation;

import java.util.*;
import java.util.function.BooleanSupplier;

/** Bounded, local-only comparison. No location APIs, files, network or navigation state. */
final class NativeRouteComparison {
    static final int MAX_CHARS=1_000_000, MAX_NODES=20_000, MAX_EDGES=40_000, MAX_TURNS=40_000;
    static String run(String input, BooleanSupplier cancelled) {
        if(input==null||input.length()>MAX_CHARS)return "limit";
        final long deadline=System.nanoTime()+4_000_000_000L;
        BooleanSupplier stop=()->cancelled.getAsBoolean()||System.nanoTime()-deadline>=0;
        try {
            if(stop.getAsBoolean())return "cancelled";
            StringTokenizer s=new StringTokenizer(input);
            int n=Integer.parseInt(s.nextToken()), m=Integer.parseInt(s.nextToken()), k=Integer.parseInt(s.nextToken()), from=Integer.parseInt(s.nextToken()), to=Integer.parseInt(s.nextToken());
            if(n<1||n>MAX_NODES||m<0||m>MAX_EDGES||k<0||k>MAX_TURNS)return "limit";
            List<NativeRouteSearch.Edge> edges=new ArrayList<>(m);Set<NativeRouteSearch.Turn> turns=new HashSet<>();
            for(int i=0;i<m;i++) {
                if(stop.getAsBoolean())return "cancelled";
                int id=Integer.parseInt(s.nextToken());if(id!=i)return "invalid";
                edges.add(new NativeRouteSearch.Edge(id,Integer.parseInt(s.nextToken()),Integer.parseInt(s.nextToken()),Double.parseDouble(s.nextToken()),false,false));
            }
            for(int i=0;i<k;i++){if(stop.getAsBoolean())return "cancelled";turns.add(new NativeRouteSearch.Turn(Integer.parseInt(s.nextToken()),Integer.parseInt(s.nextToken())));}
            if(s.hasMoreTokens())return "invalid";
            // Graph has already been filtered for the requested driving policy by the shared adapter.
            var r=NativeRouteSearch.search(n,edges,turns,from,to,true,true,50_000,stop);
            if(!"found".equals(r.status()))return r.status();
            StringBuilder result=new StringBuilder("found ").append(r.metres()).append(' ').append(from);
            for(int id:r.edges()){if(stop.getAsBoolean())return "cancelled";result.append(' ').append(edges.get(id).to());}
            return result.length()<=MAX_CHARS?result.toString():"limit";
        }catch(RuntimeException ignored){return "invalid";}
    }
}
