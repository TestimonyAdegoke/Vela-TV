package tv.vela.app;

import android.content.ContentResolver;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.database.Cursor;
import android.media.tv.TvContract;
import android.media.tv.TvContract.PreviewPrograms;
import android.media.tv.TvContract.WatchNextPrograms;
import android.net.Uri;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URISyntaxException;
import java.net.URL;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/** What the TV's apps offer: things to continue and their own picks. Apps put these in Android's shared TV listing.
    Android lets Vela read it once a parent agrees. It stays on this TV and is never sent to the account server. */
final class Shows {
    static final String PERMISSION = "android.permission.READ_TV_LISTINGS";
    private static final int PER_ROW = 12, MAX_ART = 6_000_000, KEEP_ART = 250;
    /** YouTube Kids on TVs was retired: it still lists videos, but opens only a page saying it has moved. The same videos play in YouTube. */
    private static final String KIDS = "com.google.android.youtube.tvkids", YOUTUBE = "com.google.android.youtube.tv"; private static final java.util.regex.Pattern VIDEO = java.util.regex.Pattern.compile("[\\w-]{11}");
    /** to: the app that really plays it. video: set when that is not the app that listed it. */
    private record Item(String pkg, String art, String intent, String to, String video) { }
    private static volatile Map<String, Item> items = Map.of(); private static volatile String json = "[]";
    private static final ExecutorService work = Executors.newSingleThreadExecutor();

    static boolean allowed(Context c) { return c.checkSelfPermission(PERMISSION) == PackageManager.PERMISSION_GRANTED; }
    static String list() { return json; }

    /** Reads the listing in the background, then calls back if anything changed. */
    static void refresh(Context c, Runnable changed) {
        Context app = c.getApplicationContext();
        work.execute(() -> { try { String was = json; if (allowed(app)) read(app); else { items = Map.of(); json = "[]"; } if (!was.equals(json)) changed.run(); } catch (RuntimeException e) { /* a TV without a listing, or one that refuses: the home screen works without it */ } });
    }
    private static void read(Context c) {
        ContentResolver r = c.getContentResolver(); Map<String, Item> found = new HashMap<>(); JSONArray out = new JSONArray();
        Map<Long, String> names = new HashMap<>();
        try (Cursor q = r.query(TvContract.Channels.CONTENT_URI, new String[] {"_id", TvContract.Channels.COLUMN_DISPLAY_NAME, TvContract.Channels.COLUMN_TYPE, TvContract.Channels.COLUMN_BROWSABLE}, null, null, null)) {
            while (q != null && q.moveToNext()) if (TvContract.Channels.TYPE_PREVIEW.equals(q.getString(2)) && q.getInt(3) == 1) names.put(q.getLong(0), text(q.getString(1), 60));
        } catch (RuntimeException e) { /* carry on with the rest */ }
        add(c, r, WatchNextPrograms.CONTENT_URI, true, names, found, out); add(c, r, PreviewPrograms.CONTENT_URI, false, names, found, out);
        items = found; json = out.toString();
    }
    private record Row(long order, String key, JSONObject o, Item item) { }
    private static void add(Context c, ContentResolver r, Uri from, boolean next, Map<Long, String> names, Map<String, Item> found, JSONArray out) {
        List<Row> rows = new ArrayList<>(); boolean moved = installed(c, YOUTUBE); String[] cols = {"_id", "package_name", "title", "episode_title", "short_description", "poster_art_uri", "thumbnail_uri", "intent_uri", "content_rating", "duration_millis", "last_playback_position_millis", "poster_art_aspect_ratio", "browsable", "live",
            next ? WatchNextPrograms.COLUMN_WATCH_NEXT_TYPE : PreviewPrograms.COLUMN_CHANNEL_ID, next ? WatchNextPrograms.COLUMN_LAST_ENGAGEMENT_TIME_UTC_MILLIS : PreviewPrograms.COLUMN_WEIGHT};
        try (Cursor q = r.query(from, cols, null, null, null)) {
            while (q != null && q.moveToNext()) {
                String title = text(q.getString(2), 120), art = first(q.getString(5), q.getString(6)), intent = q.getString(7), ch = next ? "" : names.get(q.getLong(14));
                if (title.isEmpty() || intent == null || intent.isEmpty() || q.getInt(12) == 0 || ch == null) continue;
                String key = (next ? "w" : "p") + q.getLong(0);
                JSONObject o = new JSONObject().put("i", key).put("p", q.getString(1)).put("t", title).put("e", text(q.getString(3), 120)).put("d", text(q.getString(4), 260)).put("a", art != null).put("r", text(q.getString(8), 200)).put("len", q.getLong(9)).put("pos", q.getLong(10)).put("ar", q.getInt(11)).put("live", q.getInt(13) == 1);
                if (next) o.put("y", q.getInt(14)); else o.put("c", q.getLong(14)).put("ch", ch);
                String video = moved && KIDS.equals(q.getString(1)) ? video(intent) : null; if (video != null) o.put("to", YOUTUBE);
                rows.add(new Row(q.getLong(15), key, o, new Item(q.getString(1), art, intent, video != null ? YOUTUBE : q.getString(1), video)));
            }
        } catch (JSONException e) { throw new IllegalStateException(e); }
        rows.sort(Comparator.comparingLong(Row::order).reversed()); Map<String, Integer> n = new HashMap<>();
        for (Row w : rows) if (n.merge(next ? "" : w.o.optString("c"), 1, Integer::sum) <= PER_ROW) { found.put(w.key, w.item); out.put(w.o); }
    }
    private static String first(String a, String b) { return a != null && !a.isEmpty() ? a : b != null && !b.isEmpty() ? b : null; }
    private static String text(String s, int max) { s = s == null ? "" : s.trim(); return s.length() > max ? s.substring(0, max) : s; }

    private static boolean installed(Context c, String p) { try { c.getPackageManager().getPackageInfo(p, 0); return true; } catch (PackageManager.NameNotFoundException e) { return false; } }
    private static String video(String intent) {
        try { Uri u = Intent.parseUri(intent, Intent.URI_INTENT_SCHEME).getData(); if (u == null || !u.isHierarchical()) return null; String v = u.getQueryParameter("v"); return v != null && VIDEO.matcher(v).matches() ? v : null; } catch (URISyntaxException | RuntimeException e) { return null; }
    }
    /** The app an item opens in, which is the one a child needs leave to use. */
    static String target(String key) { Item i = items.get(key); return i == null ? "" : i.to; }
    /** Opens one item, but only inside the app that listed it, or in YouTube for YouTube Kids. */
    static Intent open(String key) {
        Item i = items.get(key); if (i == null) return null;
        if (i.video != null) return new Intent(Intent.ACTION_VIEW, Uri.parse("https://www.youtube.com/watch?v=" + i.video)).setPackage(i.to).setFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        try {
            Intent x = Intent.parseUri(i.intent, Intent.URI_INTENT_SCHEME); if (x.getComponent() != null && !x.getComponent().getPackageName().equals(i.pkg)) return null;
            x.setSelector(null); x.setPackage(i.pkg); x.setClipData(null); x.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK); return x;
        } catch (URISyntaxException e) { return null; }
    }

    /** The picture for one item. Fetched when it is first read, so the screen never waits for it. */
    static InputStream art(Context c, String key) {
        Item i = items.get(key); if (i == null || i.art == null) return null; Context app = c.getApplicationContext();
        return new InputStream() {
            private InputStream in;
            private InputStream in() { if (in == null) try { in = new ByteArrayInputStream(fetch(app, i)); } catch (IOException | RuntimeException e) { in = new ByteArrayInputStream(new byte[0]); } return in; }
            @Override public int read() throws IOException { return in().read(); }
            @Override public int read(byte[] b, int o, int n) throws IOException { return in().read(b, o, n); }
        };
    }
    private static byte[] fetch(Context c, Item i) throws IOException {
        Uri u = Uri.parse(i.art); String scheme = String.valueOf(u.getScheme());
        if (scheme.equals("content") || scheme.equals("android.resource")) {
            if (scheme.equals("content") && u.getAuthority() != null && u.getAuthority().startsWith(c.getPackageName())) throw new IOException();
            try (InputStream in = c.getContentResolver().openInputStream(u)) { return all(in); }
        }
        if (!scheme.equals("https") && !scheme.equals("http")) throw new IOException();
        File dir = new File(c.getCacheDir(), "art"), f = new File(dir, Integer.toHexString(i.art.hashCode()) + "-" + i.art.length()); if (f.isFile()) { f.setLastModified(System.currentTimeMillis()); return Files.readAllBytes(f.toPath()); }
        HttpURLConnection h = (HttpURLConnection) new URL(i.art).openConnection();
        try {
            h.setConnectTimeout(8000); h.setReadTimeout(8000); if (h.getResponseCode() != 200) throw new IOException(); byte[] b = all(h.getInputStream());
            if (dir.isDirectory() || dir.mkdirs()) { File t = File.createTempFile("new", null, dir); Files.write(t.toPath(), b); if (!t.renameTo(f)) t.delete(); tidy(dir); } return b;
        } finally { h.disconnect(); }
    }
    private static void tidy(File dir) { File[] a = dir.listFiles(); if (a == null || a.length <= KEEP_ART) return; Arrays.sort(a, Comparator.comparingLong(File::lastModified)); for (int i = 0; i < a.length - KEEP_ART; i++) a[i].delete(); }
    private static byte[] all(InputStream in) throws IOException {
        if (in == null) throw new IOException(); ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[16384];
        for (int n; (n = in.read(b)) > 0; ) { o.write(b, 0, n); if (o.size() > MAX_ART) throw new IOException(); } return o.toByteArray();
    }
}
