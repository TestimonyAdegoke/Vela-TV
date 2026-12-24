package tv.vela.app;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.ComponentName;
import android.content.Intent;
import android.content.pm.ResolveInfo;
import android.os.Bundle;
import android.provider.Settings;
import android.speech.tts.TextToSpeech;
import android.os.SystemClock;
import android.view.KeyEvent;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.CookieManager;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebView;
import java.lang.ref.WeakReference;
import org.json.JSONException;
import org.json.JSONObject;

/** Shows the Vela interface. The page and pictures come from inside the app; only /api calls go to the server. */
public final class MainActivity extends Activity {
    private static WeakReference<MainActivity> live = new WeakReference<>(null);
    private WebView web; private Store store; private TextToSpeech voice; private volatile boolean speaks;

    /** Calls one of the functions in window.VelaTV (app/live.js), if the screen exists. */
    /** The Vela screen the family is looking at, if any. The guard asks this, because Android does not always say when Vela comes back to the front. */
    private static MainActivity seen;
    static boolean showing() { return seen != null; }
    static void js(String call) { MainActivity a = live.get(); if (a != null && a.web != null) a.runOnUiThread(() -> { if (a.web != null) a.web.evaluateJavascript("window.VelaTV&&VelaTV." + call, null); }); }

    @Override protected void onCreate(Bundle b) { super.onCreate(b); MainActivity old = live.get(); live = new WeakReference<>(this); if (old != null && old != this) old.finishAndRemoveTask(); /* opened as an app and again as Home: two pages would disagree about who is watching */ store = Store.get(this); WebView.setWebContentsDebuggingEnabled(BuildConfig.DEBUG); open(); }

    @SuppressLint({"SetJavaScriptEnabled", "AddJavascriptInterface"}) // only this app's own bundled page can run, see Client
    private void open() {
        web = Page.view(this);
        web.setRendererPriorityPolicy(WebView.RENDERER_PRIORITY_IMPORTANT, false); web.setWebViewClient(new Page(this) {
            @Override public void onPageFinished(WebView v, String url) { onNewIntent(getIntent()); }
            @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) { if (v == web) { v.destroy(); open(); } return true; }
        }); web.addJavascriptInterface(new Bridge(), "VelaNative"); setContentView(web); web.requestFocus(); web.loadUrl(BuildConfig.SERVER + "/tv");
    }
    @Override protected void onResume() { super.onResume(); seen = this; live = new WeakReference<>(this); js("resume()"); shows(); }
    private void shows() { Shows.refresh(this, () -> js("shows()")); }
    @Override public void onRequestPermissionsResult(int code, String[] names, int[] results) { super.onRequestPermissionsResult(code, names, results); shows(); js("resume()"); }
    @Override protected void onPause() { super.onPause(); if (seen == this) seen = null; }
    @Override protected void onStop() { super.onStop(); if (voice != null) voice.stop(); CookieManager.getInstance().flush(); }
    @Override protected void onDestroy() { if (seen == this) seen = null; if (live.get() == this) live.clear(); if (voice != null) { voice.shutdown(); voice = null; speaks = false; } web.destroy(); web = null; super.onDestroy(); }
    @Override public void onWindowFocusChanged(boolean f) {
        super.onWindowFocusChanged(f); if (!f) return;
        if (android.os.Build.VERSION.SDK_INT >= 30) { WindowInsetsController c = getWindow().getInsetsController(); if (c != null) { c.hide(WindowInsets.Type.systemBars()); c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE); } }
        else getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
    }
    @Override protected void onNewIntent(Intent i) {
        super.onNewIntent(i); String why = i.getStringExtra("why");
        if (why != null) js("blocked(" + JSONObject.quote(why) + "," + JSONObject.quote(String.valueOf(i.getStringExtra("app"))) + "," + JSONObject.quote(String.valueOf(i.getStringExtra("title"))) + ")"); else if (i.hasCategory(Intent.CATEGORY_HOME)) js("home()");
    }
    @Override public boolean dispatchKeyEvent(KeyEvent e) {
        if (e.getKeyCode() != KeyEvent.KEYCODE_BACK) return super.dispatchKeyEvent(e);
        if (e.getAction() == KeyEvent.ACTION_UP && !e.isCanceled()) web.evaluateJavascript("window.VelaTV?VelaTV.back():false", r -> { if (!"true".equals(r) && !isHome()) moveTaskToBack(true); });
        return true;
    }
    private boolean isHome() { ResolveInfo r = getPackageManager().resolveActivity(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME), 0); return r != null && r.activityInfo.packageName.equals(getPackageName()); }
    private boolean guarded() {
        String s = Settings.Secure.getString(getContentResolver(), Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES); if (s == null) return false; ComponentName me = new ComponentName(this, GuardService.class);
        for (String x : s.split(":")) if (me.equals(ComponentName.unflattenFromString(x))) return GuardService.on; return false;
    }

    /** What the page may ask Android for. Runs on a background thread. */
    private final class Bridge {
        @JavascriptInterface public String shows() { return Shows.list(); }
        @JavascriptInterface public boolean showsAllowed() { return Shows.allowed(MainActivity.this); }
        @JavascriptInterface public void allowShows() { if (!store.active() || "adult".equals(store.profile())) runOnUiThread(() -> requestPermissions(new String[] {Shows.PERMISSION}, 1)); }
        @JavascriptInterface public boolean play(String key) {
            if (store.active() && !"adult".equals(store.profile())) { Policy.Kid k = store.kid(store.profile()); if (k == null || !k.apps.contains(Shows.target(key))) return false; }
            Intent i = Shows.open(key); return i != null && start(i);
        }
        /** Reads a game's words aloud, for children who cannot read yet. The TV's own voice does it; not every TV has one. */
        @JavascriptInterface public boolean canSay() { runOnUiThread(() -> { if (voice == null && web != null) voice = new TextToSpeech(getApplicationContext(), s -> speaks = s == TextToSpeech.SUCCESS); }); return speaks; }
        @JavascriptInterface public void say(String text) { runOnUiThread(() -> { if (voice != null && speaks) { voice.setSpeechRate(.92f); voice.speak(text.substring(0, Math.min(400, text.length())), TextToSpeech.QUEUE_FLUSH, null, "vela"); } }); }
        @JavascriptInterface public void hush() { runOnUiThread(() -> { if (voice != null) voice.stop(); }); }
        /** Keeps the screen on while Vela waits to show the photo frame, and while it shows it. */
        @JavascriptInterface public void awake(boolean on) { runOnUiThread(() -> { if (on) getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); else { getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); FrameDream.rested = SystemClock.elapsedRealtime(); } }); }
        /** Whether Vela is the TV's own screen saver, so the frame also appears after other apps. */
        @JavascriptInterface public boolean saver() { String c = Settings.Secure.getString(getContentResolver(), "screensaver_components"); return c != null && c.contains(getPackageName() + "/"); }
        @JavascriptInterface public String apps() { return Apps.list(MainActivity.this); }
        @JavascriptInterface public String status() { try { return new JSONObject().put("guard", guarded()).put("home", isHome()).put("titles", Titles.allowed(MainActivity.this)).toString(); } catch (JSONException e) { return "{}"; } }
        @JavascriptInterface public void record(String json) { store.record(json); }
        @JavascriptInterface public void profile(String id) { store.profile(id); }
        @JavascriptInterface public boolean needsWho() { return "none".equals(store.profile()); }
        @JavascriptInterface public int pending(String kid) { return (int) store.pending(kid); }
        @JavascriptInterface public void learnPin(String pin) { store.learnPin(pin); }
        @JavascriptInterface public String checkPin(String pin) { return store.checkPin(pin); }
        @JavascriptInterface public boolean open(String pkg) { Intent i = Apps.launch(getPackageManager(), pkg); return i != null && start(i); }
        @JavascriptInterface public void settings(String what) {
            if (store.active() && !"adult".equals(store.profile())) return;
            if ("titles".equals(what) && (start(new Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS)) || start(new Intent(Settings.ACTION_APPLICATION_SETTINGS)))) return; // many TVs have no page of its own for this
            if (!start(new Intent("guard".equals(what) ? Settings.ACTION_ACCESSIBILITY_SETTINGS : "home".equals(what) ? Settings.ACTION_HOME_SETTINGS : "saver".equals(what) ? Settings.ACTION_DREAM_SETTINGS : Settings.ACTION_SETTINGS))) start(new Intent(Settings.ACTION_SETTINGS));
        }
        private boolean start(Intent i) { try { startActivity(i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return true; } catch (ActivityNotFoundException | SecurityException e) { return false; } }
    }
}
