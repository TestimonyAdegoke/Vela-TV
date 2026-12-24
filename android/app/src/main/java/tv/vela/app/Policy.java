package tv.vela.app;

import java.text.Normalizer;
import java.util.List;
import java.util.Locale;
import java.util.Set;

/** Decides whether an app may stay open. No Android code, so it can be tested on any computer. Mirrors why() in index.html. */
final class Policy {
    enum Kind { OTHER, APP, SYSTEM, CAST }

    static final class Kid {
        int weekday, weekend, bonus; double bed; long ext, used; boolean paused, cast; Set<String> apps;
    }

    /** Something a parent blocked or marked as always fine. Mirrors ruling() in app/shared.js: keep the two alike. */
    static final class Rule { boolean block; String by, value, channel, app, who; }
    static String plain(String x) { x = Normalizer.normalize(x, Normalizer.Form.NFKC).toLowerCase(Locale.ROOT); String s = x.replaceAll("[^\\p{L}\\p{N}\\p{M}]+", " ").trim(); return s.isEmpty() ? x.trim() : s; }
    private static boolean suits(Rule r, String app, String title, String channel) {
        if (r.by.equals("word")) return (" " + plain(title) + " ").contains(" " + plain(r.value) + " ");
        if (r.by.equals("channel")) return !channel.isEmpty() && plain(channel).equals(plain(r.value));
        return !title.isEmpty() && plain(title).equals(plain(r.value)) && (r.channel.isEmpty() && channel.isEmpty() ? app.equals(r.app) : plain(channel).equals(plain(r.channel)));
    }
    /** The most exact rule wins: a video before its channel, a channel before a word, one child's own before everybody's. */
    static boolean blocked(List<Rule> rules, String kid, String app, String title, String channel) {
        for (String by : new String[] {"title", "channel", "word"}) for (String who : new String[] {kid, ""}) for (Rule r : rules) if (r.by.equals(by) && r.who.equals(who) && suits(r, app, title, channel)) return r.block;
        return false;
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
