package tv.vela.app;

import java.util.Set;

/** Decides whether an app may stay open. No Android code, so it can be tested on any computer. Mirrors why() in index.html. */
final class Policy {
    enum Kind { OTHER, APP, SYSTEM, CAST }

    static final class Kid {
        int weekday, weekend, bonus; double bed; long ext, used; boolean paused, cast; Set<String> apps;
    }

    /** Seconds left today. A record from an earlier day starts fresh. */
    static long left(Kid k, boolean sameDay, boolean weekendDay, long pending) {
        long minutes = (weekendDay ? k.weekend : k.weekday) + (sameDay ? k.bonus : 0);
        return Math.max(0, minutes * 60 - (sameDay ? k.used : 0) - pending);
    }

    static boolean bedtime(Kid k, double hour, long now) { return (hour >= k.bed || hour < 6) && now > k.ext; }

    /** Returns "" when allowed, otherwise the reason. */
    static String check(Kid k, String pkg, Kind kind, long left, double hour, long now) {
        if (kind == Kind.OTHER) return "";
        if (k.paused) return "paused";
        if (bedtime(k, hour, now)) return "bed";
        if (left <= 0) return "time";
        if (kind == Kind.SYSTEM) return "system";
        if (kind == Kind.CAST) return k.cast ? "" : "cast";
        return k.apps.contains(pkg) ? "" : "app";
    }
}
