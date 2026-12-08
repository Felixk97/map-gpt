package com.maraudersmap.navigation;
public class RouteInputTest {
    static int count;
    static void valid(String a,String b,double lat,double lon){RouteInput r=RouteInput.parse(a,b);if(r.lat!=lat||r.lon!=lon)throw new AssertionError();count++;}
    static void invalid(String a,String b){try{RouteInput.parse(a,b);throw new AssertionError("accepted invalid value");}catch(IllegalArgumentException expected){count++;}}
    public static void main(String[] args){valid("3.1340","101.6863",3.134,101.6863);valid(" -90 ","180",-90,180);valid("0","0",0,0);invalid("NaN","1");invalid("1","Infinity");invalid("91","0");invalid("0","181");invalid("","1");invalid("foo","1");invalid("-91","0");System.out.println(count+"/"+count+" route input checks passed");}
}
