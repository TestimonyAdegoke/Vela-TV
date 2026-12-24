package tv.vela.app;

import android.accessibilityservice.AccessibilityService;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.graphics.Color;
import android.graphics.PixelFormat;
import android.graphics.drawable.GradientDrawable;
import android.os.Handler;
import android.os.Looper;
import android.os.PowerManager;
import android.os.SystemClock;
import android.view.Gravity;
import android.view.View;
import android.view.WindowManager;
import android.view.accessibility.AccessibilityEvent;
import android.widget.TextView;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** Watches which app is in front, counts a child's time in it, and brings Vela back when it is not allowed. */
public final class GuardService extends AccessibilityService {
    static volatile boolean on;
    private final Handler h = new Handler(Looper.getMainLooper());
    private final ExecutorService net = Executors.newSingleThreadExecutor();
    private Store store; private String front = ""; private Policy.Kind kind = Policy.Kind.OTHER;
    private long last, carry, sent, asked, pushed, warned = 99; private String warnedKid = ""; private boolean busy, dreaming; private TextView pill;

    private final BroadcastReceiver screen = new BroadcastReceiver() {
        @Override public void onReceive(Context c, Intent i) { if (Intent.ACTION_SCREEN_OFF.equals(i.getAction())) { store.profile("none"); MainActivity.js("who()"); send(); } last = 0; if (Intent.ACTION_DREAMING_STARTED.equals(i.getAction())) dreaming = true; else if (!Intent.ACTION_SCREEN_OFF.equals(i.getAction())) dreaming = false; }
    };
    private final Runnable tick = new Runnable() { @Override public void run() { h.postDelayed(this, 1000); step(); } };

    @Override protected void onServiceConnected() {
        store = Store.get(this); on = true; IntentFilter f = new IntentFilter(Intent.ACTION_SCREEN_OFF); f.addAction(Intent.ACTION_SCREEN_ON); f.addAction(Intent.ACTION_DREAMING_STARTED); f.addAction(Intent.ACTION_DREAMING_STOPPED); registerReceiver(screen, f);
        h.removeCallbacks(tick); h.post(tick); MainActivity.js("resume()");
    }
    @Override public void onDestroy() { on = false; h.removeCallbacksAndMessages(null); try { unregisterReceiver(screen); } catch (IllegalArgumentException e) { /* never connected */ } net.shutdown(); super.onDestroy(); }
    @Override public void onInterrupt() { }

    @Override public void onAccessibilityEvent(AccessibilityEvent e) {
        if (store == null || e.getPackageName() == null) return; String p = e.getPackageName().toString();
        if (p.equals(getPackageName())) { if (MainActivity.class.getName().contentEquals(String.valueOf(e.getClassName())) && !front.equals(p)) { front = p; kind = Policy.Kind.OTHER; send(); } return; }
        if (p.equals(front)) return;
        Policy.Kind k = Apps.kind(getPackageManager(), p); if (k == Policy.Kind.OTHER) return; // keyboards, dialogs and other system parts
        front = p; kind = k; last = 0; step();
    }

    private void step() {
        long now = SystemClock.elapsedRealtime(), ms = last == 0 ? 0 : now - last; last = now;
        if (now - sent > 15000 && (store.unsent() || store.untold())) send(); // time used without internet goes out as soon as there is some, whatever is open
        if (MainActivity.showing()) { front = getPackageName(); kind = Policy.Kind.OTHER; hide(); return; } // already here: nothing to count, and nobody to send back
        if (dreaming || kind == Policy.Kind.OTHER || !store.active() || !getSystemService(PowerManager.class).isInteractive()) return;
        String who = store.profile(); if (who.equals("adult")) return;
        Policy.Kid kid = store.kid(who); if (kid == null) { back("who", ""); return; }
        if (now - asked >= 4000 && !busy) { asked = now; busy = true; net.execute(() -> { if (store.news()) store.sync(); h.post(() -> busy = false); }); } // a pause or extra time from the phone. Asked here because Android slows a hidden page down
        String why = Policy.check(kid, front, kind, store.left(who, kid), Store.hour(), System.currentTimeMillis());
        if (!why.isEmpty()) { back(why, ""); return; }
        Titles.Now on = Titles.now(this, front); String title = on == null ? "" : on.title();
        if (!title.isEmpty() && on.playing() && store.blocked(who, front, title, on.by())) { on.player().getTransportControls().pause(); store.watched(who, front, title, on.by(), 0, true); back("show", title); return; }
        if (title.isEmpty() || on.playing()) store.watched(who, front, title, title.isEmpty() ? "" : on.by(), ms, false); // paused on something does not count as watching it
        carry += ms; if (carry >= 1000) { store.add(who, carry / 1000); carry %= 1000; }
        long left = store.left(who, kid); if (!who.equals(warnedKid)) { warnedKid = who; warned = 99; } if (left > 330) warned = 99;
        for (long m : new long[] {1, 5}) if (left > 0 && left <= m * 60 && warned > m) { warned = m; say(m == 1 ? "1 minute left" : m + " minutes left"); break; }
        if (now - sent > 15000) send();
    }
    private void send() {
        sent = SystemClock.elapsedRealtime(); if (busy || !store.active()) return; busy = true;
        net.execute(() -> { store.sync(); h.post(() -> busy = false); });
    }
    private void back(String why, String title) {
        long now = SystemClock.elapsedRealtime(); if (now - pushed < 1500) return; pushed = now; hide();
        startActivity(new Intent(this, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP).putExtra("why", why).putExtra("app", front).putExtra("title", title));
    }

    private void hide() { if (pill != null) { getSystemService(WindowManager.class).removeView(pill); pill = null; } }
    private void say(String text) {
        hide(); float d = getResources().getDisplayMetrics().density; TextView t = pill = new TextView(this); t.setText(text); t.setTextSize(20); t.setTextColor(Color.rgb(17, 17, 17)); t.setPadding((int) (26 * d), (int) (13 * d), (int) (26 * d), (int) (13 * d));
        GradientDrawable g = new GradientDrawable(); g.setColor(Color.rgb(245, 245, 247)); g.setCornerRadius(40 * d); t.setBackground(g); t.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
        WindowManager.LayoutParams l = new WindowManager.LayoutParams(-2, -2, WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY, WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE | WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE, PixelFormat.TRANSLUCENT);
        l.gravity = Gravity.BOTTOM | Gravity.CENTER_HORIZONTAL; l.y = (int) (40 * d); getSystemService(WindowManager.class).addView(t, l); h.postDelayed(() -> { if (pill == t) hide(); }, 7000);
    }
}
