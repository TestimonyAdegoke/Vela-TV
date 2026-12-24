/* Prepares the big picture behind the TV's home screen, away from the page, so a press of the remote never waits for it.
   In: { n, file, bg, px, W, H }, with W and H the screen in dots. Out: { n, wash, pic }: a soft full-screen wash, and the picture itself, or null when it is too small or upright.
   With wall set, the file is the wallpaper: wash is then the whole wallpaper, sharp, with its veil.
   The fades and the veil under the words are painted in here once: a TV's graphics chip is too slow to work them out for every frame. */
'use strict';
const sheet = (w, h) => new OffscreenCanvas(Math.max(1, Math.round(w)), Math.max(1, Math.round(h)));
// willReadFrequently keeps the work on the processor. On the graphics chip it would hold up the screen.
const pen = c => c.getContext('2d', { willReadFrequently: true });
/* The part of the picture inside any black bars: [x, y, width, height]. */
function inside(m) {
  const W = 96, H = 120, g = pen(sheet(W, H)); g.drawImage(m, 0, 0, W, H);
  const d = g.getImageData(0, 0, W, H).data, dark = (x, y) => { const i = (y * W + x) * 4; return Math.max(d[i], d[i + 1], d[i + 2]) < 28; };
  const row = y => { for (let x = 0; x < W; x++) if (!dark(x, y)) return false; return true; }, col = x => { for (let y = 0; y < H; y++) if (!dark(x, y)) return false; return true; };
  const run = (f, n, back) => { let i = 0; while (i < n && f(back ? n - 1 - i : i)) i++; return i; };
  // Bars come in pairs of the same size. A dark sky on one side only is part of the picture.
  const bars = (f, n) => { const a = run(f, n), b = run(f, n, true); return a && b && Math.abs(a - b) < 4 && a + b < n * .5 ? [(a + 1) / n, (b + 1) / n] : [0, 0]; };
  const [t, u] = bars(row, H), [l, r] = bars(col, W); return [l * m.width, t * m.height, (1 - l - r) * m.width, (1 - t - u) * m.height];
}
function fade(g, x0, y0, x1, y1, stops) { const f = g.createLinearGradient(x0, y0, x1, y1); for (const [at, c] of stops) f.addColorStop(at, c); g.fillStyle = f; g.fillRect(0, 0, g.canvas.width, g.canvas.height); }
/* Darker (or lighter, in a light look) to the left and below, where the words are. x, y: where this sheet sits on a screen of W by H. */
function veil(g, x, y, W, H, bg) {
  const c = a => bg + Math.round(a * 255).toString(16).padStart(2, '0');
  fade(g, -x, 0, W - x, 0, [[0, c(.86)], [.45, c(.4)], [.75, c(0)]]); fade(g, 0, H - y, 0, -y, [[0, c(.92)], [.45, c(.5)], [.8, c(0)]]);
}
const SOFT = [[0, '#0000'], [.12, '#0001'], [.3, '#0007'], [.46, '#000e'], [.55, '#000']];
/* The same veil as .scn.wall::after in index.html. */
function wallpaper(m, W, H, bg) {
  const c = sheet(W, H), g = pen(c), z = Math.max(W / m.width, H / m.height), a = v => bg + Math.round(v * 255).toString(16).padStart(2, '0'); g.imageSmoothingQuality = 'high';
  g.drawImage(m, (W - m.width * z) / 2, (H - m.height * z) / 2, m.width * z, m.height * z);
  fade(g, 0, H, 0, 0, [[0, a(.82)], [.62, a(0)]]); fade(g, 0, 0, W, 0, [[0, a(.58)], [.55, a(0)]]); fade(g, 0, 0, 0, H, [[0, a(.62)], [.24, a(0)]]); return c.transferToImageBitmap();
}
onmessage = async ({ data: { n, file, bg, wall, W, H } }) => {
  try {
    const m = await createImageBitmap(file); if (wall) { const wash = wallpaper(m, W, H, bg); m.close(); file.close?.(); postMessage({ n, wash }, [wash]); return; }
    const [x, y, w, h] = inside(m);
    const s = sheet(96, 54), g = pen(s); g.filter = 'blur(10px) saturate(1.35)'; g.drawImage(m, x, y, w, h, -14, -14, 124, 82);
    const c = sheet(480, 270), k = pen(c); k.imageSmoothingQuality = 'high'; k.drawImage(s, 0, 0, 480, 270); veil(k, 0, 0, 480, 270, bg);
    const wash = c.transferToImageBitmap(), pw = Math.min(W * .66, w * 1.25); let pic = null;
    if (w > h && pw >= W * .3) {
      const p = sheet(pw, pw * h / w), q = pen(p); q.imageSmoothingQuality = 'high'; q.drawImage(m, x, y, w, h, 0, 0, p.width, p.height);
      veil(q, W - p.width, 0, W, H, bg); q.globalCompositeOperation = 'destination-in'; fade(q, 0, 0, p.width, 0, SOFT); fade(q, 0, p.height, 0, 0, SOFT); pic = p.transferToImageBitmap();
    }
    m.close(); postMessage({ n, wash, pic }, pic ? [wash, pic] : [wash]);
  } catch (e) { postMessage({ n }); }
};
