package tv.vela.app;

import android.content.Context;
import android.content.Intent;
import android.content.pm.ApplicationInfo;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.content.res.Resources;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.drawable.AdaptiveIconDrawable;
import android.graphics.drawable.BitmapDrawable;
import android.graphics.drawable.Drawable;
import android.provider.Settings;
import android.util.DisplayMetrics;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/** The apps on this TV: names, pictures, and which ones are part of the system. */
final class Apps {
    static final String STORE = "com.android.vending", CAST = "com.google.android.apps.mediashell";

    static Intent launch(PackageManager pm, String pkg) { Intent i = pm.getLeanbackLaunchIntentForPackage(pkg); return i != null ? i : pm.getLaunchIntentForPackage(pkg); }

    /** Settings, the installer, the store and other home screens. A child could use these to switch protection off. */
    static Set<String> system(PackageManager pm) {
        Set<String> s = new HashSet<>(Set.of(STORE, "com.android.settings", "com.android.tv.settings", "com.google.android.packageinstaller", "com.android.packageinstaller"));
        ResolveInfo r = pm.resolveActivity(new Intent(Settings.ACTION_SETTINGS), 0); if (r != null && !r.activityInfo.packageName.equals("android")) s.add(r.activityInfo.packageName);
        for (ResolveInfo h : pm.queryIntentActivities(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME), 0)) s.add(h.activityInfo.packageName);
        s.remove(BuildConfig.APPLICATION_ID); return s;
    }
    static Policy.Kind kind(PackageManager pm, String pkg) {
        if (pkg.equals(CAST)) return Policy.Kind.CAST;
        if (system(pm).contains(pkg)) return Policy.Kind.SYSTEM;
        return launch(pm, pkg) != null ? Policy.Kind.APP : Policy.Kind.OTHER;
    }

    /** p package, n name, c kind, b has a TV banner, s the app store, x a system tool that was not made for TV screens. */
    static String list(Context c) {
        PackageManager pm = c.getPackageManager(); Set<String> sys = system(pm); Map<String, JSONObject> out = new TreeMap<>();
        for (String cat : new String[] {Intent.CATEGORY_LEANBACK_LAUNCHER, Intent.CATEGORY_LAUNCHER})
            for (ResolveInfo r : pm.queryIntentActivities(new Intent(Intent.ACTION_MAIN).addCategory(cat), 0)) {
                ApplicationInfo a = r.activityInfo.applicationInfo; String p = a.packageName, n = String.valueOf(a.loadLabel(pm)).trim();
                if (p.equals(c.getPackageName()) || p.equals(CAST) || n.isEmpty() || sys.contains(p) && !p.equals(STORE)) continue;
                boolean leanback = cat.equals(Intent.CATEGORY_LEANBACK_LAUNCHER), game = a.category == ApplicationInfo.CATEGORY_GAME || (a.flags & ApplicationInfo.FLAG_IS_GAME) != 0;
                try { out.putIfAbsent(n.toLowerCase() + p, new JSONObject().put("p", p).put("n", n.length() > 60 ? n.substring(0, 60) : n).put("c", game ? "game" : a.category == ApplicationInfo.CATEGORY_AUDIO ? "music" : "watch").put("b", leanback && bannerId(r) != 0).put("s", p.equals(STORE)).put("x", !leanback && (a.flags & ApplicationInfo.FLAG_SYSTEM) != 0)); }
                catch (JSONException e) { throw new IllegalStateException(e); }
            }
        return new JSONArray(out.values()).toString();
    }

    /** Which banner an app has, without drawing it. 0 means none. */
    private static int bannerId(ResolveInfo r) { return r.activityInfo.banner != 0 ? r.activityInfo.banner : r.activityInfo.applicationInfo.banner; }

    /** The sharpest version an app ships, instead of the one Android would pick for this screen. */
    private static Drawable sharp(PackageManager pm, ApplicationInfo a, int id) {
        if (id == 0) return null;
        try { return pm.getResourcesForApplication(a).getDrawableForDensity(id, DisplayMetrics.DENSITY_XXXHIGH, null); }
        catch (PackageManager.NameNotFoundException | Resources.NotFoundException e) { return null; }
    }
    /** The app's own TV banner at its true size: never enlarged, and without any empty border. */
    static byte[] banner(PackageManager pm, String p) {
        Intent i = pm.getLeanbackLaunchIntentForPackage(p); ResolveInfo r = i == null ? null : pm.resolveActivity(i, 0); if (r == null) return null;
        int id = bannerId(r); Drawable d = sharp(pm, r.activityInfo.applicationInfo, id); if (d == null) d = r.activityInfo.loadBanner(pm); if (d == null) return null;
        int w = 640, h = 360; if (d instanceof BitmapDrawable b && b.getBitmap() != null) { w = Math.min(960, b.getBitmap().getWidth()); h = Math.round(w * (float) b.getBitmap().getHeight() / b.getBitmap().getWidth()); }
        Bitmap b = draw(d, w, h); int t = 0, e = h, l = 0, g = w;
        while (t < h / 3 && clear(b, 0, t, w, 1)) t++; while (e > h * 2 / 3 && clear(b, 0, e - 1, w, 1)) e--; while (l < w / 3 && clear(b, l, 0, 1, h)) l++; while (g > w * 2 / 3 && clear(b, g - 1, 0, 1, h)) g--;
        return png(t > 0 || l > 0 || e < h || g < w ? Bitmap.createBitmap(b, l, t, g - l, e - t) : b);
    }
    private static boolean clear(Bitmap b, int x, int y, int w, int h) { int[] c = new int[w * h]; b.getPixels(c, 0, w, x, y, w, h); for (int v : c) if (Color.alpha(v) > 24) return false; return true; }
    /** The app's icon, large enough for any place it is used. */
    static byte[] icon(PackageManager pm, String p) {
        try { ApplicationInfo a = pm.getApplicationInfo(p, 0); Drawable d = sharp(pm, a, a.icon); return png(draw(d != null ? d : pm.getApplicationIcon(p), 256, 256)); }
        catch (PackageManager.NameNotFoundException e) { return null; }
    }
    /** Some apps keep a better copy of their logo than the icon they show. Used when it is there, otherwise the icon. */
    private static final Map<String, String> BETTER = Map.of("com.netflix.ninja", "mipmap/ic_banner", "com.amazon.amazonvideo.livingroom", "drawable/recommendations_icon", "com.alldigital.android.livingscriptures", "drawable/ic_gradient_logo_icon", "com.graymatrix.did", "drawable/ic_banner");
    /** The app's logo as a solid object (see Logo) and, in "tone", the two colours that go with it. Drawn once for each version of an app, then kept. */
    static synchronized byte[] logo(Context c, String p, boolean tone) {
        PackageManager pm = c.getPackageManager();
        try {
            PackageInfo i = pm.getPackageInfo(p, 0); File dir = new File(c.getCacheDir(), "logos1"); String name = p + "-" + i.lastUpdateTime; File png = new File(dir, name + ".png"), txt = new File(dir, name + ".json");
            if (!png.isFile() || !txt.isFile()) {
                Bitmap b = source(pm, i.applicationInfo); int w = b.getWidth(), h = b.getHeight(); int[] px = new int[w * h]; b.getPixels(px, 0, w, 0, 0, w, h); Logo.Art a = Logo.make(px, w, h); if (a == null) return null;
                if (!dir.isDirectory() && !dir.mkdirs()) return null; File[] old = dir.listFiles((d, n) -> n.startsWith(p + "-")); if (old != null) for (File f : old) f.delete();
                Files.write(png.toPath(), png(Bitmap.createBitmap(a.px(), Logo.W, Logo.H, Bitmap.Config.ARGB_8888))); Files.write(txt.toPath(), String.format("{\"c\":\"#%06x\",\"h\":\"#%06x\",\"l\":%d}", a.tile(), a.hue(), a.left()).getBytes(StandardCharsets.UTF_8));
            }
            return Files.readAllBytes((tone ? txt : png).toPath());
        } catch (PackageManager.NameNotFoundException | IOException e) { return null; }
    }
    private static Bitmap source(PackageManager pm, ApplicationInfo a) throws PackageManager.NameNotFoundException {
        Drawable d = null; String n = BETTER.get(a.packageName); if (n != null) d = sharp(pm, a, pm.getResourcesForApplication(a).getIdentifier(n, null, a.packageName));
        if (d == null) d = sharp(pm, a, a.icon); if (d == null) d = pm.getApplicationIcon(a);
        if (d instanceof AdaptiveIconDrawable x && x.getForeground() != null) { // both layers, without the round mask, cut to the part Android shows
            Bitmap b = Bitmap.createBitmap(512, 512, Bitmap.Config.ARGB_8888); Canvas k = new Canvas(b); for (Drawable l : new Drawable[] {x.getBackground(), x.getForeground()}) if (l != null) { l.setBounds(-128, -128, 640, 640); l.draw(k); } return b;
        }
        int w = 512, h = 512; if (d instanceof BitmapDrawable b && b.getBitmap() != null) { float s = Math.min(1, 640f / Math.max(b.getBitmap().getWidth(), b.getBitmap().getHeight())); w = Math.max(1, Math.round(b.getBitmap().getWidth() * s)); h = Math.max(1, Math.round(b.getBitmap().getHeight() * s)); }
        return draw(d, w, h);
    }
    private static Bitmap draw(Drawable d, int w, int h) { Bitmap b = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888); d.setFilterBitmap(true); d.setBounds(0, 0, w, h); d.draw(new Canvas(b)); return b; }
    private static byte[] png(Bitmap b) { ByteArrayOutputStream o = new ByteArrayOutputStream(); b.compress(Bitmap.CompressFormat.PNG, 100, o); return o.toByteArray(); }
}
