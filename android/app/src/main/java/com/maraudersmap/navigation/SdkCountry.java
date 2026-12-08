package com.maraudersmap.navigation;

import com.amap.api.navi.NaviSetting;

/** No native routing unless the installed SDK can explicitly select Malaysia. */
final class SdkCountry {
    private SdkCountry() {}
    static boolean supportsMalaysia() {
        try { return SdkCountryMethod.supports(NaviSetting.class); }
        catch (RuntimeException | LinkageError unavailable) { return false; }
    }
    static boolean selectMalaysia() {
        try { return SdkCountryMethod.select(NaviSetting.class); }
        catch (RuntimeException | LinkageError unavailable) { return false; }
    }
}
