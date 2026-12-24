package tv.vela.app;

import java.util.List;
import java.util.Set;

/** Run with: javac -d out app/src/main/java/tv/vela/app/Policy.java app/src/main/java/tv/vela/app/Watch.java app/src/test/PolicyTest.java && java -cp out tv.vela.app.PolicyTest */
class PolicyTest {
    static void is(Object want, Object got, String what) { if (!want.equals(got)) throw new AssertionError(what + ": wanted " + want + ", got " + got); }
    static Policy.Rule rule(boolean block, String by, String v, String c, String who) { Policy.Rule r = new Policy.Rule(); r.block = block; r.by = by; r.value = v; r.channel = c; r.app = "yt"; r.who = who; return r; }
    static void rules() {
        List<Policy.Rule> l = List.of(rule(true, "title", "Scary Clown 3", "Fright TV", ""), rule(true, "channel", "Bad Channel", "", ""), rule(false, "title", "Good one", "Bad Channel", ""), rule(true, "word", "clown", "", "a"), rule(true, "word", "\u1ECDm\u1ECD", "", ""), rule(true, "title", "Episode 1", "", ""));
        Object[][] t = {{"b", "yt", "SCARY  clown: 3!", "fright tv", true}, {"b", "yt", "Scary Clown 3", "Other", false}, {"b", "yt", "x", "bad channel", true}, {"b", "yt", "Good One", "Bad Channel", false}, {"a", "yt", "The Clown Show", "", true}, {"b", "yt", "The Clown Show", "", false}, {"a", "yt", "Clownfish", "", false},
            {"b", "yt", "\u00C0w\u1ECDn \u1ECCm\u1ECD Wa", "", true}, {"b", "yt", "Episode 1", "", true}, {"b", "netflix", "Episode 1", "", false}, {"b", "yt", "", "", false}};
        for (Object[] x : t) is(x[4], Policy.blocked(l, (String) x[0], (String) x[1], (String) x[2], (String) x[3]), "blocked " + x[2] + " / " + x[3]);
        Watch w = new Watch(); for (int i = 0; i < 9; i++) w.tick("a", "yt", "One", "C", i * 1000, 1000, false); is(0, w.due().size(), "a glimpse is left out"); w.tick("a", "yt", "One", "C", 9000, 1000, false); is(1, w.due().size(), "ten seconds count");
        Watch.Item one = w.due().get(0); is(10L, one.seconds(), "seconds"); one.sent = one.stamp(); is(0, w.due().size(), "sent"); w.tick("a", "yt", "Two", "C", 10000, 1000, true); is("Two", w.due().get(0).title, "stopped ones are told at once");
        is(one, w.tick("a", "yt", "One", "C", 20000, 1000, false), "back to the same show"); is(1, (int) w.due().stream().filter(x -> x == one).count(), "more time is sent again"); is(false, one == w.tick("b", "yt", "One", "C", 21000, 1000, false), "another child");
        one.sent = one.stamp(); is(false, one == w.tick("a", "yt", "One", "C", 20000 + Watch.AGAIN, 1000, false), "half an hour later it is a new one");
    }
    public static void main(String[] a) {
        Policy.Kid k = new Policy.Kid(); k.weekday = 60; k.weekend = 90; k.bonus = 15; k.used = 1800; k.bed = 20.5; k.apps = Set.of("yt"); Policy.Kind app = Policy.Kind.APP;
        is(2700L, Policy.left(k, true, false, 0), "weekday with bonus"); is(4400L, Policy.left(k, true, true, 100), "weekend less unsent time"); is(3600L, Policy.left(k, false, false, 0), "new day starts fresh"); is(0L, Policy.left(k, true, false, 9999), "never negative");
        is("", Policy.check(k, "yt", app, 60, 18, 0), "allowed app"); is("app", Policy.check(k, "tiktok", app, 60, 18, 0), "app not allowed"); is("time", Policy.check(k, "yt", app, 0, 18, 0), "time up");
        is("bed", Policy.check(k, "yt", app, 60, 20.5, 1), "bedtime"); is("bed", Policy.check(k, "yt", app, 60, 5.9, 1), "before six"); is("", Policy.check(k, "yt", app, 60, 6, 1), "six o'clock");
        k.ext = 500; is("", Policy.check(k, "yt", app, 60, 21, 400), "extra time after bedtime"); is("bed", Policy.check(k, "yt", app, 60, 21, 501), "extra time over"); k.ext = 0;
        is("system", Policy.check(k, "settings", Policy.Kind.SYSTEM, 60, 18, 0), "settings"); is("cast", Policy.check(k, "cast", Policy.Kind.CAST, 60, 18, 0), "casting off"); is("", Policy.check(k, "keyboard", Policy.Kind.OTHER, 0, 23, 1), "system parts are left alone");
        rules(); k.paused = true; is("paused", Policy.check(k, "yt", app, 60, 18, 0), "paused"); System.out.println("Policy: all checks passed");
    }
}
