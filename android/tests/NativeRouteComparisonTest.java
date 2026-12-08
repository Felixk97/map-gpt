package com.maraudersmap.navigation;
public final class NativeRouteComparisonTest {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    public static void main(String[] args){
        String graph="4 4 0 0 3\n0 0 1 10\n1 1 3 10\n2 0 2 15\n3 2 3 15\n";
        check(NativeRouteComparison.run(graph,()->false).equals("found 20.0 0 1 3"));
        check(NativeRouteComparison.run(graph.replace("4 4 0","4 4 1")+"0 1\n",()->false).equals("found 30.0 0 2 3"));
        check(NativeRouteComparison.run("2 1 0 1 0\n0 0 1 10\n",()->false).equals("no-path"));
        check(NativeRouteComparison.run(graph,()->true).equals("cancelled"));
        check(NativeRouteComparison.run(graph+"bad",()->false).equals("invalid"));
        check(NativeRouteComparison.run(graph.replace("0 0 1 10","0 0 1 NaN"),()->false).equals("invalid"));
        check(NativeRouteComparison.run(graph.replace("0 0 1 10","2 0 1 10"),()->false).equals("invalid"));
        check(NativeRouteComparison.run("20001 0 0 0 1",()->false).equals("limit"));
        check(NativeRouteComparison.run("x".repeat(1000001),()->false).equals("limit"));
        System.out.println("Native comparison checks passed");
    }
}
