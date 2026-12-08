package com.maraudersmap.navigation;
public final class SdkCountryMethodTest {
    public static class Good { static int calls; public static boolean updateCountryCode(String code){calls++;return "MY".equals(code);} }
    public static class VoidMethod { public static void updateCountryCode(String code){if(!"MY".equals(code))throw new AssertionError();} }
    public static class Missing {}
    public static class Instance { public boolean updateCountryCode(String code){return true;} }
    public static class WrongReturn { public static int updateCountryCode(String code){return 1;} }
    public static class Refused { public static boolean updateCountryCode(String code){return false;} }
    public static class NullResult { public static Boolean updateCountryCode(String code){return null;} }
    public static class Broken { public static void updateCountryCode(String code){throw new IllegalStateException("fixture");} }
    private static void check(boolean ok){if(!ok)throw new AssertionError();}
    public static void main(String[] args){
        check(SdkCountryMethod.supports(Good.class));check(Good.calls==0);
        check(SdkCountryMethod.select(Good.class));check(Good.calls==1);
        check(SdkCountryMethod.supports(VoidMethod.class)&&SdkCountryMethod.select(VoidMethod.class));
        for(Class<?> c:new Class<?>[]{Missing.class,Instance.class,WrongReturn.class}){check(!SdkCountryMethod.supports(c));check(!SdkCountryMethod.select(c));}
        for(Class<?> c:new Class<?>[]{Refused.class,NullResult.class,Broken.class}){check(SdkCountryMethod.supports(c));check(!SdkCountryMethod.select(c));}
        System.out.println("17/17 SDK country compatibility checks passed");
    }
}
