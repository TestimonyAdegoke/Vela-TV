package tv.vela.app;

import java.util.Set;

/** Run with: javac -d out app/src/main/java/tv/vela/app/Policy.java app/src/test/PolicyTest.java && java -cp out tv.vela.app.PolicyTest */
class PolicyTest {
    static void is(Object want, Object got, String what) { if (!want.equals(got)) throw new AssertionError(what + ": wanted " + want + ", got " + got); }
    public static void main(String[] a) {
        Policy.Kid k = new Policy.Kid(); k.weekday = 60; k.weekend = 90; k.bonus = 15; k.used = 1800; k.bed = 20.5; k.apps = Set.of("yt"); Policy.Kind app = Policy.Kind.APP;
        is(2700L, Policy.left(k, true, false, 0), "weekday with bonus"); is(4400L, Policy.left(k, true, true, 100), "weekend less unsent time"); is(3600L, Policy.left(k, false, false, 0), "new day starts fresh"); is(0L, Policy.left(k, true, false, 9999), "never negative");
        is("", Policy.check(k, "yt", app, 60, 18, 0), "allowed app"); is("app", Policy.check(k, "tiktok", app, 60, 18, 0), "app not allowed"); is("time", Policy.check(k, "yt", app, 0, 18, 0), "time up");
        is("bed", Policy.check(k, "yt", app, 60, 20.5, 1), "bedtime"); is("bed", Policy.check(k, "yt", app, 60, 5.9, 1), "before six"); is("", Policy.check(k, "yt", app, 60, 6, 1), "six o'clock");
        k.ext = 500; is("", Policy.check(k, "yt", app, 60, 21, 400), "extra time after bedtime"); is("bed", Policy.check(k, "yt", app, 60, 21, 501), "extra time over"); k.ext = 0;
        is("system", Policy.check(k, "settings", Policy.Kind.SYSTEM, 60, 18, 0), "settings"); is("cast", Policy.check(k, "cast", Policy.Kind.CAST, 60, 18, 0), "casting off"); is("", Policy.check(k, "keyboard", Policy.Kind.OTHER, 0, 23, 1), "system parts are left alone");
        k.paused = true; is("paused", Policy.check(k, "yt", app, 60, 18, 0), "paused"); System.out.println("Policy: all checks passed");
    }
}
