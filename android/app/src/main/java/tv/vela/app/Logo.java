package tv.vela.app;

import java.util.Arrays;

/** Draws an app's own logo as a solid object: lifted off its background, given thickness, lit from above.
    Plain arithmetic on pixels, so it can be tried on any computer. Works for every app, with nothing downloaded. */
final class Logo {
    static final int W = 640, H = 360;
    private static final int DEPTH = 13;
    /** px the logo on a clear 640 by 360 canvas, tile the colour for the tile behind it, hue the app's own colour, left where the logo starts. */
    record Art(int[] px, int tile, int hue, int left) { }
    private record Cut(float[] rgb, float[] a, int w, int h, float[] edge) { }

    static Art make(int[] argb, int w, int h) {
        float[] rgb = new float[w * h * 3], a = new float[w * h];
        for (int i = 0; i < a.length; i++) { int c = argb[i]; a[i] = (c >>> 24) / 255f; rgb[i * 3] = (c >> 16 & 255) / 255f; rgb[i * 3 + 1] = (c >> 8 & 255) / 255f; rgb[i * 3 + 2] = (c & 255) / 255f; }
        Cut c = cut(rgb, a, w, h); if (c == null) c = slab(rgb, a, w, h); return c == null ? null : solid(c);
    }

    /** Finds the logo itself. A logo on a clear background is used as it is; otherwise the background is worked out from the edges and taken away. */
    private static Cut cut(float[] rgb, float[] a, int w, int h) {
        int[] b = box(a, w, h, .5f); if (b == null) return null; int bw = b[2] - b[0], bh = b[3] - b[1], n = 0; for (float v : a) if (v > .5f) n++;
        if (Math.max(Math.max(a[0], a[w - 1]), Math.max(a[(h - 1) * w], a[h * w - 1])) < .5f) {
            if (n < .9f * bw * bh) return new Cut(rgb, a, w, h, null);
            int k = Math.round(.085f * bw), nw = bw - 2 * k, nh = bh - 2 * k; if (nw < 20 || nh < 20) return null; // a rounded plate: look inside its corners
            float[] r2 = new float[nw * nh * 3], a2 = new float[nw * nh];
            for (int y = 0; y < nh; y++) { int s = (y + b[1] + k) * w + b[0] + k; System.arraycopy(rgb, s * 3, r2, y * nw * 3, nw * 3); System.arraycopy(a, s, a2, y * nw, nw); }
            rgb = r2; a = a2; w = nw; h = nh;
        }
        if (w < 20 || h < 20) return null;
        float[] bg = new float[w * h * 3], d = new float[w * h], edge = new float[3];
        for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) {
            int i = y * w + x; float u = x / (w - 1f), v = y / (h - 1f), dh = 0, dv = 0;
            for (int c = 0; c < 3; c++) { float p = rgb[i * 3 + c]; dh = Math.max(dh, Math.abs(p - across(rgb, w, y, u, c))); dv = Math.max(dv, Math.abs(p - down(rgb, w, h, x, v, c))); }
            for (int c = 0; c < 3; c++) bg[i * 3 + c] = dh < dv ? across(rgb, w, y, u, c) : down(rgb, w, h, x, v, c);
            d[i] = Math.min(dh, dv);
        }
        for (int c = 0; c < 3; c++) { float s = 0; for (int x = 0; x < w; x++) s += rgb[(2 * w + x) * 3 + c] + rgb[((h - 3) * w + x) * 3 + c]; for (int y = 0; y < h; y++) s += rgb[(y * w + 2) * 3 + c] + rgb[(y * w + w - 3) * 3 + c]; edge[c] = s / (2 * w + 2 * h); }
        float[] big = new float[d.length]; int m = 0; for (float v : d) if (v > .12f) big[m++] = v;
        if (m < .012f * d.length || m > .8f * d.length) return null; // nothing there, or a picture and not a logo
        Arrays.sort(big, 0, m); float full = big[(int) (m * .7f)] * .9f; float[] al = new float[d.length], col = rgb.clone();
        for (int i = 0; i < al.length; i++) al[i] = clamp((d[i] - .03f) / Math.max(.05f, full - .03f));
        boolean[] near = null; if (light(edge) > .85f) { near = grow(outside(al, w, h), w, h); for (int i = 0; i < al.length; i++) if (!near[i]) al[i] = 1; } // a white background goes, but white inside the logo stays, such as the triangle in a play button
        for (int i = 0; i < al.length; i++) if (al[i] > .02f && (near == null || near[i])) for (int c = 0; c < 3; c++) col[i * 3 + c] = clamp((rgb[i * 3 + c] - (1 - al[i]) * bg[i * 3 + c]) / al[i]);
        return new Cut(col, al, w, h, edge);
    }
    /** For icons that are pictures: the whole icon becomes a rounded block. */
    private static Cut slab(float[] rgb, float[] a, int w, int h) {
        int[] b = box(a, w, h, .5f); if (b == null) return null; float[] m = a.clone(); float r = .2f * (b[2] - b[0]);
        for (int y = b[1]; y < b[3]; y++) for (int x = b[0]; x < b[2]; x++) { float dx = Math.max(0, Math.max(b[0] + r - x, x - (b[2] - 1 - r))), dy = Math.max(0, Math.max(b[1] + r - y, y - (b[3] - 1 - r))); m[y * w + x] *= clamp(r - (float) Math.hypot(dx, dy) + .5f); }
        return new Cut(rgb, m, w, h, null);
    }

    private static Art solid(Cut k) {
        int[] b = box(k.a, k.w, k.h, .3f); if (b == null) return null; int bw = b[2] - b[0], bh = b[3] - b[1]; float s = Math.min(430f / bw, 205f / bh); int nw = Math.round(bw * s), nh = Math.round(bh * s), ox = (W - nw) / 2, oy = (H - nh) / 2 - 6, N = W * H;
        float[] al = new float[N], col = new float[N * 3], out = new float[N * 4]; float sharp = s > 1.3f ? s / 1.3f : 1;
        for (int y = 0; y < nh; y++) for (int x = 0; x < nw; x++) {
            int i = (y + oy) * W + x + ox; float r = 0, g = 0, bl = 0, t = 0, n = 0; int q = s >= 1 ? 1 : (int) Math.ceil(1 / s);
            for (int j = 0; j < q; j++) for (int l = 0; l < q; l++) { // smooth when enlarging, averaged when shrinking
                float fx = b[0] + (x + (l + .5f) / q) / s - .5f, fy = b[1] + (y + (j + .5f) / q) / s - .5f; int x0 = (int) Math.floor(fx), y0 = (int) Math.floor(fy);
                for (int c = 0; c < 4; c++) { int xx = fit(x0 + (c & 1), k.w), yy = fit(y0 + (c >> 1), k.h), p = yy * k.w + xx; float wt = ((c & 1) == 1 ? fx - x0 : 1 - fx + x0) * ((c >> 1) == 1 ? fy - y0 : 1 - fy + y0), aw = wt * k.a[p]; r += k.rgb[p * 3] * aw; g += k.rgb[p * 3 + 1] * aw; bl += k.rgb[p * 3 + 2] * aw; t += aw; n += wt; }
            }
            if (t > .001f) { col[i * 3] = r / t; col[i * 3 + 1] = g / t; col[i * 3 + 2] = bl / t; } al[i] = clamp((t / n - .5f) * sharp + .5f);
            if (sharp == 1) al[i] = clamp(t / n);
        }
        float[] shadow = blur(blur(al, 13), 13), soft = blur(blur(al, 4), 4); double[] mean = new double[4];
        for (int i = 0; i < N; i++) { int f = i - 26 * W; if (f >= 0) out[i * 4 + 3] = shadow[f] * .62f; if (al[i] > .5f) { for (int c = 0; c < 3; c++) mean[c] += col[i * 3 + c]; mean[3]++; } }
        for (int z = DEPTH; z > 0; z--) { float dim = .34f + .26f * (1 - z / (float) DEPTH); for (int y = oy; y < oy + nh; y++) for (int x = ox; x < ox + nw; x++) { int f = y * W + x; if (al[f] > 0) over(out, f + z * W, col[f * 3] * dim, col[f * 3 + 1] * dim, col[f * 3 + 2] * dim, al[f]); } }
        for (int y = oy; y < oy + nh; y++) for (int x = ox; x < ox + nw; x++) {
            int i = y * W + x; if (al[i] <= 0) continue; float g = (soft[i + 1] - soft[i - 1]) * .225f + (soft[i + W] - soft[i - W]) * .45f, hi = clamp(g * 9) * .55f, lo = clamp(-g * 9) * .38f, k2 = (1.06f - .2f * (y - oy) / nh) * (1 - lo);
            float[] v = new float[3]; for (int c = 0; c < 3; c++) { v[c] = Math.min(1, col[i * 3 + c] * k2); v[c] += (1 - v[c]) * hi; } over(out, i, v[0], v[1], v[2], al[i]);
        }
        int[] px = new int[N]; for (int i = 0; i < N; i++) { float t = out[i * 4 + 3]; if (t > .004f) px[i] = Math.round(t * 255) << 24 | b8(out[i * 4] / t) << 16 | b8(out[i * 4 + 1] / t) << 8 | b8(out[i * 4 + 2] / t); }
        float[] m = new float[3], dark = {.055f, .06f, .075f}, tile = new float[3]; boolean own = k.edge != null && light(k.edge) <= .85f; for (int c = 0; c < 3; c++) { m[c] = (float) (mean[c] / Math.max(1, mean[3])); tile[c] = own ? k.edge[c] : dark[c] * .8f + m[c] * .2f; }
        return new Art(px, rgb(tile), rgb(own ? k.edge : m), ox);
    }

    private static void over(float[] o, int i, float r, float g, float b, float a) { i *= 4; if (i < 0 || i >= o.length) return; float k = 1 - a; o[i] = r * a + o[i] * k; o[i + 1] = g * a + o[i + 1] * k; o[i + 2] = b * a + o[i + 2] * k; o[i + 3] = a + o[i + 3] * k; }
    private static float across(float[] p, int w, int y, float u, int c) { return p[(y * w + 2) * 3 + c] * (1 - u) + p[(y * w + w - 3) * 3 + c] * u; }
    private static float down(float[] p, int w, int h, int x, float v, int c) { return p[(2 * w + x) * 3 + c] * (1 - v) + p[((h - 3) * w + x) * 3 + c] * v; }
    private static float clamp(float v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
    private static int fit(int v, int n) { return v < 0 ? 0 : v >= n ? n - 1 : v; }
    private static float light(float[] c) { return c[0] * .299f + c[1] * .587f + c[2] * .114f; }
    private static int b8(float v) { return Math.round(clamp(v) * 255); }
    private static int rgb(float[] c) { return b8(c[0]) << 16 | b8(c[1]) << 8 | b8(c[2]); }
    /** left, top, right, bottom of everything more solid than "min". */
    private static int[] box(float[] a, int w, int h, float min) { int l = w, t = h, r = 0, b = 0; for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) if (a[y * w + x] > min) { l = Math.min(l, x); t = Math.min(t, y); r = Math.max(r, x + 1); b = Math.max(b, y + 1); } return r - l < 4 || b - t < 4 ? null : new int[] {l, t, r, b}; }
    private static boolean[] outside(float[] a, int w, int h) {
        boolean[] o = new boolean[w * h]; int[] q = new int[w * h]; int n = 0;
        for (int i = 0; i < o.length; i++) { int x = i % w, y = i / w; if ((x == 0 || y == 0 || x == w - 1 || y == h - 1) && a[i] < .5f) { o[i] = true; q[n++] = i; } }
        for (int k = 0; k < n; k++) { int i = q[k], x = i % w; for (int j : new int[] {x > 0 ? i - 1 : -1, x < w - 1 ? i + 1 : -1, i - w, i + w}) if (j >= 0 && j < o.length && !o[j] && a[j] < .5f) { o[j] = true; q[n++] = j; } } return o;
    }
    private static boolean[] grow(boolean[] o, int w, int h) { boolean[] g = new boolean[o.length]; for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) if (o[y * w + x]) for (int j = Math.max(0, y - 2); j <= Math.min(h - 1, y + 2); j++) for (int i = Math.max(0, x - 2); i <= Math.min(w - 1, x + 2); i++) g[j * w + i] = true; return g; }
    private static float[] blur(float[] a, int r) {
        float[] t = new float[a.length], o = new float[a.length]; float k = 1f / (2 * r + 1);
        for (int y = 0; y < H; y++) { float s = 0; for (int x = -r; x < W; x++) { if (x + r < W) s += a[y * W + x + r]; if (x - r - 1 >= 0) s -= a[y * W + x - r - 1]; if (x >= 0) t[y * W + x] = s * k; } }
        for (int x = 0; x < W; x++) { float s = 0; for (int y = -r; y < H; y++) { if (y + r < H) s += t[(y + r) * W + x]; if (y - r - 1 >= 0) s -= t[(y - r - 1) * W + x]; if (y >= 0) o[y * W + x] = s * k; } } return o;
    }
}
