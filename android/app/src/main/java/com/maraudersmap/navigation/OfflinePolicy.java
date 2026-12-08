package com.maraudersmap.navigation;
/** Connection selection is only for a new, explicitly requested journey. */
final class OfflinePolicy {
    static final String WEB="https://jalantuju.netlify.app/";
    static final String AREAS=WEB+"offline-area.html";
    static final String ROUTES=WEB+"offline-nav.html";
    enum Choice { ONLINE_SDK, LOCAL_BROWSER, KEEP_ACTIVE }
    static Choice choose(boolean validatedInternet, boolean active) {
        return active?Choice.KEEP_ACTIVE:validatedInternet?Choice.ONLINE_SDK:Choice.LOCAL_BROWSER;
    }
    static RouteInput localTarget(RouteInput target) {
        return target!=null&&target.lat>=0&&target.lat<=8&&target.lon>=99&&target.lon<=120?target:null;
    }
    static boolean canOpenAmap(boolean hasKey, boolean consent, boolean downloading, boolean validatedInternet) {
        return hasKey && consent && (!downloading || validatedInternet);
    }
    static boolean validKey(String key){return key!=null && key.matches("[A-Za-z0-9]{32}") && !key.equals("0".repeat(32));}
}
