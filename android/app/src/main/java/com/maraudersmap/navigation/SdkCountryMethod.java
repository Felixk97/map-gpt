package com.maraudersmap.navigation;

import java.lang.reflect.Method;
import java.lang.reflect.Modifier;

/** Probe the SDK signature without invoking it or requesting location. */
final class SdkCountryMethod {
    private SdkCountryMethod() {}
    private static Method lookup(Class<?> type) throws NoSuchMethodException {
        Method m = type.getMethod("updateCountryCode", String.class);
        Class<?> r = m.getReturnType();
        if (!Modifier.isStatic(m.getModifiers()) || !(r == void.class || r == boolean.class || r == Boolean.class))
            throw new NoSuchMethodException("Unsupported country selector");
        return m;
    }
    static boolean supports(Class<?> type) {
        try { lookup(type); return true; }
        catch (ReflectiveOperationException | RuntimeException | LinkageError e) { return false; }
    }
    static boolean select(Class<?> type) {
        try {
            Method m = lookup(type);
            Object result = m.invoke(null, "MY");
            return m.getReturnType() == void.class || Boolean.TRUE.equals(result);
        } catch (ReflectiveOperationException | RuntimeException | LinkageError e) { return false; }
    }
}
