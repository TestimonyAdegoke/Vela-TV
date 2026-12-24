package tv.vela.app;

import android.content.Context;
import android.content.SharedPreferences;
import android.provider.Settings;
import android.webkit.CookieManager;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.time.DayOfWeek;
import java.time.LocalDate;
import java.time.LocalTime;
import java.util.ArrayList;
import java.util.Base64;
import java.util.HashSet;
import java.util.List;
import java.util.UUID;
import javax.crypto.SecretKeyFactory;
import javax.crypto.spec.PBEKeySpec;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/** What the guard needs to remember: the last family record, who is watching, and screen time not yet sent. */
final class Store {
    private static Store one;
    static synchronized Store get(Context c) { return one == null ? one = new Store(c.getApplicationContext()) : one; }

    private final SharedPreferences p;
    private JSONObject doc;

    private Store(Context c) {
        p = c.getSharedPreferences("vela", Context.MODE_PRIVATE);
        try { doc = new JSONObject(p.getString("doc", "")); } catch (JSONException e) { doc = null; } rules(); seen();
        // After the TV restarts, someone has to say who is watching.
        int boot = Settings.Global.getInt(c.getContentResolver(), Settings.Global.BOOT_COUNT, 0);
        if (boot != p.getInt("boot", -1)) p.edit().putInt("boot", boot).putString("profile", "none").apply();
    }

    synchronized void record(String json) {
        try { doc = json.isEmpty() ? null : new JSONObject(json); } catch (JSONException e) { return; } rules();
        SharedPreferences.Editor e = p.edit().putString("doc", json);
        if (json.isEmpty()) { watch.items.clear(); e.remove("watched"); } if (json.isEmpty()) e.remove("waiting").remove("pin").remove("pinbad").remove("pinuntil"); // unlinked: keep nothing about the family
        e.apply();
    }
    synchronized String profile() { return p.getString("profile", "adult"); }
    synchronized void profile(String id) { if (!id.equals(profile())) p.edit().putString("profile", id).apply(); }
    /** True once the TV is linked and there is a child to protect. */
    synchronized boolean active() { return doc != null && kids().length() > 0; }

    private JSONArray kids() { JSONArray a = doc == null ? null : doc.optJSONArray("kids"); return a == null ? new JSONArray() : a; }
    static String today() { return LocalDate.now().toString(); }

    /** The rules for the child who is watching, or null if nobody has been chosen. */
    synchronized Policy.Kid kid(String id) {
        JSONArray a = kids();
        for (int i = 0; i < a.length(); i++) {
            JSONObject o = a.optJSONObject(i); if (o == null || !id.equals(o.optString("id"))) continue;
            Policy.Kid k = new Policy.Kid();
            k.weekday = o.optInt("wk"); k.weekend = o.optInt("we"); k.bonus = o.optInt("bonus"); k.bed = o.optDouble("bed", 20); k.ext = o.optLong("ext"); k.used = o.optLong("used");
            k.paused = o.optBoolean("paused") || o.optInt("paused") == 1; k.cast = o.optBoolean("cast") || o.optInt("cast") == 1; k.apps = new HashSet<>();
            JSONArray l = o.optJSONArray("apps"); for (int j = 0; l != null && j < l.length(); j++) k.apps.add(l.optString(j));
            return k;
        }
        return null;
    }
    /** The family's photo frame settings. */
    synchronized JSONObject frame() { JSONObject o = doc == null ? null : doc.optJSONObject("home"); return o == null ? new JSONObject() : o; }
    synchronized long left(String id, Policy.Kid k) {
        DayOfWeek d = LocalDate.now().getDayOfWeek();
        return Policy.left(k, today().equals(doc == null ? "" : doc.optString("day")), d == DayOfWeek.SATURDAY || d == DayOfWeek.SUNDAY, pending(id));
    }
    static double hour() { LocalTime t = LocalTime.now(); return t.getHour() + t.getMinute() / 60.0; }

    /* ---------- Screen time on its way to the server ---------- */
    private JSONArray waiting() { try { return new JSONArray(p.getString("waiting", "[]")); } catch (JSONException e) { return new JSONArray(); } }
    synchronized boolean unsent() { return !"[]".equals(p.getString("waiting", "[]")); }
    synchronized long pending(String kid) {
        long n = 0; JSONArray a = waiting();
        for (int i = 0; i < a.length(); i++) { JSONObject g = a.optJSONObject(i); if (kid.equals(g.optString("kid")) && today().equals(g.optString("day"))) n += g.optLong("n"); }
        return n;
    }
    synchronized void add(String kid, long seconds) {
        try {
            JSONArray a = waiting(); JSONObject g = a.length() == 0 ? null : a.getJSONObject(a.length() - 1);
            // A group that was already sent is never changed, because the server may have counted it.
            if (g == null || g.optBoolean("sent") || !kid.equals(g.getString("kid")) || !today().equals(g.getString("day"))) a.put(g = new JSONObject().put("id", UUID.randomUUID().toString()).put("kid", kid).put("day", today()).put("n", 0));
            g.put("n", g.getLong("n") + seconds); p.edit().putString("waiting", a.toString()).apply();
        } catch (JSONException e) { throw new IllegalStateException(e); }
    }

    /* ---------- What a child watches, and what is blocked ---------- */
    private final Watch watch = new Watch(); private long wrote; private volatile List<Policy.Rule> rules = List.of();
    private void rules() {
        List<Policy.Rule> l = new ArrayList<>(); JSONArray a = doc == null ? null : doc.optJSONArray("rules");
        for (int i = 0; a != null && i < a.length(); i++) { JSONObject o = a.optJSONObject(i); if (o == null) continue; Policy.Rule r = new Policy.Rule(); r.block = "block".equals(o.optString("act")); r.by = o.optString("by"); r.value = o.optString("v"); r.channel = o.optString("c"); r.app = o.optString("p"); r.who = o.optString("who"); l.add(r); }
        rules = l;
    }
    boolean blocked(String kid, String app, String title, String channel) { return Policy.blocked(rules, kid, app, title, channel); }
    private void seen() {
        try { JSONArray a = new JSONArray(p.getString("watched", "[]")); for (int i = 0; i < a.length(); i++) { JSONObject o = a.getJSONObject(i); Watch.Item x = new Watch.Item(); x.id = o.getString("id"); x.kid = o.getString("kid"); x.app = o.getString("p"); x.title = o.getString("t"); x.by = o.getString("c"); x.at = o.getLong("at"); x.last = o.getLong("last"); x.ms = o.getLong("s") * 1000; x.sent = o.getLong("sent"); x.held = o.getBoolean("held"); watch.items.add(x); } } catch (JSONException e) { watch.items.clear(); }
    }
    private static JSONObject out(Watch.Item x) throws JSONException { return new JSONObject().put("id", x.id).put("kid", x.kid).put("p", x.app).put("t", x.title).put("c", x.by).put("at", x.at).put("s", x.seconds()).put("held", x.held); }
    private void keep() { try { JSONArray a = new JSONArray(); for (Watch.Item x : watch.items) a.put(out(x).put("last", x.last).put("sent", x.sent)); p.edit().putString("watched", a.toString()).apply(); } catch (JSONException e) { throw new IllegalStateException(e); } }
    /** Adds time to what is playing, unless the family has turned history off. Written down every ten seconds, not every second. */
    synchronized void watched(String kid, String app, String title, String by, long ms, boolean held) {
        if (doc == null || frame().optInt("hist", 1) == 0) return; long now = System.currentTimeMillis(); watch.tick(kid, app, title, by, now, ms, held); if (held || Math.abs(now - wrote) > 10000) { wrote = now; keep(); }
    }
    /** Sends what is new in the history. An item that is sent again with more time replaces itself on the server. */
    private void tell(String cookie) throws java.io.IOException, JSONException {
        List<Watch.Item> l; List<Long> stamps = new ArrayList<>(); JSONArray a = new JSONArray();
        synchronized (this) { l = watch.due(); for (Watch.Item x : l) { a.put(out(x)); stamps.add(x.stamp()); } } if (l.isEmpty()) return;
        if (post("/api/watch/add", new JSONObject().put("items", a), cookie) == null) return;
        synchronized (this) { for (int i = 0; i < l.size(); i++) l.get(i).sent = stamps.get(i); keep(); }
    }
    synchronized boolean untold() { return !watch.due().isEmpty(); }
    private static JSONObject post(String path, JSONObject body, String cookie) throws java.io.IOException, JSONException {
        HttpURLConnection c = (HttpURLConnection) new URL(BuildConfig.SERVER + path).openConnection();
        try {
            c.setConnectTimeout(8000); c.setReadTimeout(8000); c.setRequestMethod("POST"); c.setDoOutput(true);
            c.setRequestProperty("Content-Type", "application/json"); c.setRequestProperty("Origin", BuildConfig.SERVER); c.setRequestProperty("X-Vela", "tv"); c.setRequestProperty("Cookie", cookie);
            c.getOutputStream().write(body.toString().getBytes(StandardCharsets.UTF_8)); return c.getResponseCode() == 200 ? new JSONObject(read(c.getInputStream())) : null;
        } finally { c.disconnect(); }
    }

    /** Whether the record changed since it was last fetched. A small question, so it can be asked often. */
    boolean news() {
        String cookie = CookieManager.getInstance().getCookie(BuildConfig.SERVER); if (cookie == null || !cookie.contains("vela_tv=")) return false;
        HttpURLConnection c = null;
        try {
            c = (HttpURLConnection) new URL(BuildConfig.SERVER + "/api/changes?as=tv").openConnection(); c.setConnectTimeout(8000); c.setReadTimeout(8000); c.setRequestProperty("Cookie", cookie);
            return c.getResponseCode() == 200 && !new JSONObject(read(c.getInputStream())).optString("mark").equals(mark);
        } catch (java.io.IOException | JSONException e) { return false; } finally { if (c != null) c.disconnect(); }
    }
    private volatile String mark = "";
    /** Sends waiting time and fetches the newest record. Runs off the main thread. */
    boolean sync() {
        String cookie = CookieManager.getInstance().getCookie(BuildConfig.SERVER); if (cookie == null || !cookie.contains("vela_tv=")) return false;
        try {
            JSONArray groups = new JSONArray(); HashSet<String> ids = new HashSet<>();
            synchronized (this) {
                JSONArray a = waiting();
                for (int i = 0; i < a.length() && i < 100; i++) { JSONObject g = a.getJSONObject(i).put("sent", true); ids.add(g.getString("id")); groups.put(new JSONObject().put("id", g.getString("id")).put("ops", new JSONArray().put(new JSONArray().put("used").put(g.getString("kid")).put(g.getLong("n")).put(g.getString("day"))))); }
                p.edit().putString("waiting", a.toString()).apply();
            }
            JSONObject r = post("/api/sync", new JSONObject().put("groups", groups), cookie); if (r == null) return false;
            synchronized (this) {
                JSONArray a = waiting(), rest = new JSONArray(); for (int i = 0; i < a.length(); i++) if (!ids.contains(a.getJSONObject(i).getString("id"))) rest.put(a.get(i));
                p.edit().putString("waiting", rest.toString()).apply();
                mark = r.optString("mark");
                if (doc != null) record(r.getJSONObject("doc").toString()); // null means the TV was unlinked meanwhile
            }
            tell(cookie); return true;
        } catch (java.io.IOException | JSONException e) { return false; }
    }
    static String read(InputStream in) throws java.io.IOException {
        ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[16384]; for (int n; (n = in.read(b)) > 0; ) o.write(b, 0, n); in.close(); return o.toString("UTF-8");
    }

    /* ---------- The PIN with no internet. Only used to choose the parent profile ---------- */
    private static byte[] stretch(String pin, byte[] salt) {
        try { return SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256").generateSecret(new PBEKeySpec(pin.toCharArray(), salt, 120000, 256)).getEncoded(); } catch (java.security.GeneralSecurityException e) { throw new IllegalStateException(e); }
    }
    private static final java.util.concurrent.ExecutorService learning = java.util.concurrent.Executors.newSingleThreadExecutor();
    /** In the background: the stretching is slow on purpose, and the screen must not wait for it. */
    void learnPin(String pin) {
        learning.execute(() -> {
            byte[] salt = new byte[16]; new SecureRandom().nextBytes(salt); Base64.Encoder b = Base64.getEncoder(); String kept = b.encodeToString(salt) + ":" + b.encodeToString(stretch(pin, salt));
            synchronized (this) { if (doc != null) p.edit().putString("pin", kept).putInt("pinbad", 0).putLong("pinuntil", 0).apply(); }
        });
    }
    synchronized String checkPin(String pin) {
        String saved = p.getString("pin", null); if (saved == null) return "unknown";
        long now = System.currentTimeMillis(); if (p.getLong("pinuntil", 0) > now) return "slow";
        int bad = p.getInt("pinbad", 0) + 1; p.edit().putInt("pinbad", bad).putLong("pinuntil", bad % 5 == 0 ? now + 300000 : 0).commit();
        String[] s = saved.split(":"); Base64.Decoder b = Base64.getDecoder();
        if (!MessageDigest.isEqual(stretch(pin, b.decode(s[0])), b.decode(s[1]))) return bad % 5 == 0 ? "slow" : "no";
        p.edit().putInt("pinbad", 0).putLong("pinuntil", 0).apply(); return "ok";
    }
}
