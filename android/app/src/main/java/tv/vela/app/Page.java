package tv.vela.app;

import android.annotation.SuppressLint;
import android.graphics.Color;
import android.net.Uri;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.util.Base64;
import java.util.Map;
import android.content.Context;

/** Loads the interface from inside the app. Only /api calls go to the server. Shared by the main screen and the screen saver. */
class Page extends WebViewClient {
    private final Context ctx; Page(Context c) { ctx = c.getApplicationContext(); }
    private final Uri home = Uri.parse(BuildConfig.SERVER);
    private boolean ours(Uri u) { return home.getScheme().equals(u.getScheme()) && home.getEncodedAuthority().equals(u.getEncodedAuthority()); }
    @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return !(ours(r.getUrl()) && "/tv".equals(r.getUrl().getPath())); }
    @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
        Uri u = r.getUrl(); if (!ours(u)) return null; String p = String.valueOf(u.getPath()); if (p.startsWith("/api/")) return null;
        try {
            if (p.equals("/tv")) return page();
            if (p.matches("/app/[a-z]+\\.js")) return ok("text/javascript", ctx.getAssets().open("web" + p), "no-cache");
            if (p.matches("/voice/[a-z0-9-]+\\.(bin|json)")) return ok(p.endsWith("json") ? "application/json" : "application/octet-stream", ctx.getAssets().open("web" + p), "no-cache");
            if (p.matches("/img/[a-z]+\\.webp")) return ok("image/webp", ctx.getAssets().open("web" + p), "max-age=86400");
            if (p.matches("/img/[a-z-]+\\.jpg")) return ok("image/jpeg", ctx.getAssets().open("web" + p), "max-age=86400");
            if (p.matches("/native/(icon|mark)/[\\w.]+")) { String a = p.substring(13); byte[] b = p.startsWith("/native/icon") ? Apps.banner(ctx.getPackageManager(), a) : Apps.icon(ctx.getPackageManager(), a); if (b != null) return ok("image/png", new ByteArrayInputStream(b), "max-age=86400"); }
            if (p.matches("/native/(logo|tone)/[\\w.]+")) { boolean tone = p.startsWith("/native/tone"); byte[] b = Apps.logo(ctx, p.substring(13), tone); if (b != null) return ok(tone ? "application/json" : "image/png", new ByteArrayInputStream(b), "max-age=3600"); }
            if (p.matches("/native/art/[wp]\\d+")) { InputStream in = Shows.art(ctx, p.substring(12)); if (in != null) return ok("image/jpeg", in, "max-age=3600"); }
        } catch (IOException e) { /* not found */ }
        return new WebResourceResponse("text/plain", "utf-8", 404, "Not found", Map.of(), new ByteArrayInputStream(new byte[0]));
    }
    private WebResourceResponse ok(String type, InputStream in, String cache) { return new WebResourceResponse(type, type.startsWith("image") || type.endsWith("stream") ? null : "utf-8", 200, "OK", Map.of("Cache-Control", cache), in); }
    private WebResourceResponse page() throws IOException {
        byte[] n = new byte[16]; new SecureRandom().nextBytes(n); String nonce = Base64.getEncoder().encodeToString(n), tag = "<script nonce=\"" + nonce + "\">";
        String html = Store.read(ctx.getAssets().open("web/index.html")).replaceFirst("<meta name=\"viewport\"[^>]*>", "<meta name=\"viewport\" content=\"width=1600\">").replace("<script>", tag + "window.VELA={\"mode\":\"tv\"}</script><script src=\"/app/shared.js\"></script><script src=\"/app/live.js\"></script>\n" + tag);
        return new WebResourceResponse("text/html", "utf-8", 200, "OK", Map.of("Cache-Control", "no-store", "Content-Security-Policy", "default-src 'none'; script-src 'self' 'nonce-" + nonce + "'; style-src 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data: blob:; media-src blob:; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-src 'none'"), new ByteArrayInputStream(html.getBytes(StandardCharsets.UTF_8)));
    }

    @SuppressLint("SetJavaScriptEnabled") // only this app's own bundled page can run
    static WebView view(Context c) {
        WebView web = new WebView(c); web.setBackgroundColor(Color.rgb(8, 9, 12)); WebSettings s = web.getSettings(); s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setAllowFileAccess(false); s.setAllowContentAccess(false); s.setTextZoom(100); s.setUseWideViewPort(true); s.setLoadWithOverviewMode(true);
        return web;
    }
}
