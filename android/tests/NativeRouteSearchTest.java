package com.maraudersmap.navigation;
import java.util.*;
public final class NativeRouteSearchTest {
    static NativeRouteSearch.Edge e(int id,int from,int to,double m,boolean highway,boolean toll){return new NativeRouteSearch.Edge(id,from,to,m,highway,toll);}
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    static NativeRouteSearch.Result route(List<NativeRouteSearch.Edge> es,Set<NativeRouteSearch.Turn> turns,boolean highway,boolean toll){return NativeRouteSearch.search(5,es,turns,0,3,highway,toll,100,()->false);}
    public static void main(String[] args){
        var es=List.of(e(0,0,1,10,false,false),e(1,1,3,10,false,false),e(2,0,2,4,true,true),e(3,2,3,4,true,false),e(4,1,4,5,false,false),e(5,4,3,10,false,false));
        check(route(es,Set.of(),false,false).edges().equals(List.of(0,1)));
        check(route(es,Set.of(),true,false).edges().equals(List.of(0,1)));
        check(route(es,Set.of(),true,true).edges().equals(List.of(2,3)));
        check(route(es,Set.of(new NativeRouteSearch.Turn(0,1)),false,false).edges().equals(List.of(0,4,5)));
        check(NativeRouteSearch.search(5,es,Set.of(),3,0,true,true,100,()->false).status().equals("no-path"));
        check(NativeRouteSearch.search(5,es,Set.of(),0,3,true,true,1,()->false).status().equals("limit"));
        check(NativeRouteSearch.search(5,es,Set.of(),0,3,true,true,100,()->true).status().equals("cancelled"));
        try{route(List.of(e(0,0,1,-1,false,false)),Set.of(),false,false);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{route(es,Set.of(new NativeRouteSearch.Turn(0,3)),false,false);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{route(es,Set.of(),false,true);throw new AssertionError();}catch(IllegalArgumentException expected){}
        int nodes=1000;var chain=new ArrayList<NativeRouteSearch.Edge>();
        for(int i=0;i<nodes-1;i++)chain.add(e(i,i,i+1,1,false,false));
        var count=new java.util.concurrent.atomic.AtomicInteger();
        check(NativeRouteSearch.search(nodes,chain,Set.of(),0,nodes-1,true,true,2000,()->count.incrementAndGet()>3*nodes+10).status().equals("cancelled"));
        check(NativeRouteSearch.search(nodes,chain,Set.of(),0,nodes-1,true,true,2000,()->false).edges().size()==nodes-1);
        System.out.println("Native search kernel checks passed; no map graph adapter exercised.");
    }
}
