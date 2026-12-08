package com.maraudersmap.navigation;
final class RouteInput {
    final double lat, lon;
    RouteInput(double lat, double lon) {
        if (!Double.isFinite(lat) || !Double.isFinite(lon) || lat < -90 || lat > 90 || lon < -180 || lon > 180)
            throw new IllegalArgumentException("Invalid coordinates");
        this.lat=lat; this.lon=lon;
    }
    static RouteInput parse(String latitude, String longitude) {
        return new RouteInput(Double.parseDouble(latitude.trim()),Double.parseDouble(longitude.trim()));
    }
}
