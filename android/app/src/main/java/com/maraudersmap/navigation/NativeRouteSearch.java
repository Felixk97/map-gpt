package com.maraudersmap.navigation;

import java.util.*;
import java.util.function.BooleanSupplier;

/** Experimental native search kernel. Input must be an independently validated directed
 * road graph. No OSM parsing, snapping, or provider-data conversion is done here.
 * Not used for live guidance until graph adapter parity is established. */
final class NativeRouteSearch {
    static final int MAX_NODES=200_000, MAX_EDGES=500_000, MAX_STATES=250_000;
    record Edge(int id,int from,int to,double metres,boolean motorway,boolean toll) {}
    record Turn(int incoming,int outgoing) {}
    record Result(String status,List<Integer> edges,double metres) {}
    private record State(int node,int incoming) {}
    private record Entry(State state,double cost) {}
    private static Result unavailable(String status){return new Result(status,Collections.emptyList(),0);}
    static Result search(int nodes,List<Edge> edges,Set<Turn> forbidden,int start,int end,
                         boolean motorway,boolean allowToll,int maxStates,BooleanSupplier cancelled){
        if(nodes<1||nodes>MAX_NODES||edges==null||edges.size()>MAX_EDGES||forbidden==null||forbidden.size()>MAX_EDGES||start<0||start>=nodes||end<0||end>=nodes||allowToll&&!motorway||maxStates<1||maxStates>MAX_STATES||cancelled==null)
            throw new IllegalArgumentException("Invalid graph or policy");
        Map<Integer,List<Edge>> adjacency=new HashMap<>(); Map<Integer,Edge> byId=new HashMap<>();
        for(Edge e:edges){
            if(cancelled.getAsBoolean())return unavailable("cancelled");
            if(e==null||e.id()<0||e.from()<0||e.from()>=nodes||e.to()<0||e.to()>=nodes||!Double.isFinite(e.metres())||e.metres()<=0||e.metres()>1_000_000||byId.putIfAbsent(e.id(),e)!=null)
                throw new IllegalArgumentException("Invalid directed edge");
            if((motorway||!e.motorway())&&(allowToll||!e.toll())) adjacency.computeIfAbsent(e.from(),k->new ArrayList<>()).add(e);
        }
        Map<Integer,Set<Integer>> blocked=new HashMap<>();
        for(Turn t:forbidden){if(cancelled.getAsBoolean())return unavailable("cancelled");if(t==null||!byId.containsKey(t.incoming())||!byId.containsKey(t.outgoing())||byId.get(t.incoming()).to()!=byId.get(t.outgoing()).from())throw new IllegalArgumentException("Invalid turn restriction");blocked.computeIfAbsent(t.incoming(),k->new HashSet<>()).add(t.outgoing());}
        byId.clear();
        State initial=new State(start,-1);Map<State,Double> distance=new HashMap<>();Map<State,State> previous=new HashMap<>();
        PriorityQueue<Entry> queue=new PriorityQueue<>(Comparator.comparingDouble(Entry::cost));distance.put(initial,0d);queue.add(new Entry(initial,0));int expansions=0;long examined=0;
        while(!queue.isEmpty()){
            if(cancelled.getAsBoolean())return unavailable("cancelled");Entry current=queue.remove();State state=current.state();if(current.cost()!=distance.getOrDefault(state,Double.POSITIVE_INFINITY))continue;
            if(++expansions>maxStates)return unavailable("limit");
            if(state.node()==end){List<Integer> path=new ArrayList<>();for(State s=state;!s.equals(initial);s=previous.get(s)){if(cancelled.getAsBoolean())return unavailable("cancelled");path.add(s.incoming());}if(cancelled.getAsBoolean())return unavailable("cancelled");Collections.reverse(path);return new Result("found",Collections.unmodifiableList(path),current.cost());}
            Set<Integer> blockedNext=blocked.get(state.incoming());
            for(Edge edge:adjacency.getOrDefault(state.node(),Collections.emptyList())){
                if(cancelled.getAsBoolean())return unavailable("cancelled");
                if(++examined>Math.min(2_000_000L,32L*maxStates))return unavailable("limit");
                if(blockedNext!=null&&blockedNext.contains(edge.id()))continue;
                State next=new State(edge.to(),edge.id());double cost=current.cost()+edge.metres();if(cost>=distance.getOrDefault(next,Double.POSITIVE_INFINITY))continue;
                if(!distance.containsKey(next)&&distance.size()>=maxStates)return unavailable("limit");
                if(queue.size()>=maxStates)return unavailable("limit");
                distance.put(next,cost);previous.put(next,state);queue.add(new Entry(next,cost));
            }
        }
        return unavailable("no-path");
    }
}
