package tv.vela.app;

import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.service.dreams.DreamService;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebView;
import org.json.JSONObject;

/** The photo frame as the TV's screen saver, for when another app is left idle. A parent picks it in the TV's own settings. */
public final class FrameDream extends DreamService {
    /** When the main screen last let the TV sleep. A frame that has run its hours there must not start again here. */
    static volatile long rested = -1;
    private final Handler h = new Handler(Looper.getMainLooper()); private WebView web;

    @Override public void onAttachedToWindow() {
        super.onAttachedToWindow(); setInteractive(false); setFullscreen(true);
        web = Page.view(this); web.setWebViewClient(new Page(this) { @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) { finish(); return true; } });
        setContentView(web); web.loadUrl(BuildConfig.SERVER + "/tv?frame");
    }
    @Override public void onDreamingStarted() {
        super.onDreamingStarted(); JSONObject o = Store.get(this).frame(); long now = SystemClock.elapsedRealtime();
        if (rested >= 0 && now - rested < 20 * 60000L) { rested = -1; finish(); return; }
        h.postDelayed(this::finish, o.optInt("hours", 4) * 3600000L); // then Android turns the screen off
    }
    @Override public void onDetachedFromWindow() { h.removeCallbacksAndMessages(null); if (web != null) { web.destroy(); web = null; } super.onDetachedFromWindow(); }
}
