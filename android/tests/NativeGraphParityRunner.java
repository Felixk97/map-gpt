package com.maraudersmap.navigation;
import java.util.*;
/** Desktop-only runner for prefiltered graph parity checks; never starts navigation. */
public final class NativeGraphParityRunner {
 public static void main(String[] args){
  try(Scanner s=new Scanner(System.in)){s.useLocale(Locale.US);int n=s.nextInt(),m=s.nextInt(),k=s.nextInt(),from=s.nextInt(),to=s.nextInt();
   if(n<1||n>NativeRouteSearch.MAX_NODES||m<0||m>NativeRouteSearch.MAX_EDGES||k<0||k>NativeRouteSearch.MAX_EDGES)throw new IllegalArgumentException("Graph budget");
   List<NativeRouteSearch.Edge> edges=new ArrayList<>();Set<NativeRouteSearch.Turn> turns=new HashSet<>();
   for(int i=0;i<m;i++)edges.add(new NativeRouteSearch.Edge(s.nextInt(),s.nextInt(),s.nextInt(),s.nextDouble(),false,false));
   for(int i=0;i<k;i++)turns.add(new NativeRouteSearch.Turn(s.nextInt(),s.nextInt()));
   if(s.hasNext())throw new IllegalArgumentException("Unexpected graph data");
   var r=NativeRouteSearch.search(n,edges,turns,from,to,true,true,NativeRouteSearch.MAX_STATES,()->false);
   System.out.println(r.status()+" "+r.metres());
   System.out.println(String.join(" ",r.edges().stream().map(String::valueOf).toList()));
  }
 }
}
