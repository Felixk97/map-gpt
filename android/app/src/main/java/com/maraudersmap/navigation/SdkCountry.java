package com.maraudersmap.navigation;

import com.amap.api.navi.NaviSetting;
import java.lang.reflect.Method;
import java.lang.reflect.Modifier;

/** Malaysia selection is optional in the SDK binary, but required before native route requests. */
final class SdkCountry {
    private SdkCountry() {}
    static boolean selectMalaysia() {
        try {
            Method method = NaviSetting.class.getMethod("updateCountryCode", String.class);
            if (!Modifier.isStatic(method.getModifiers())) return false;
            Object result = method.invoke(null, "MY");
            return !(result instanceof Boolean) || Boolean.TRUE.equals(result);
        } catch (ReflectiveOperationException | RuntimeException | LinkageError unavailable) {
            return false;
        }
    }
}
