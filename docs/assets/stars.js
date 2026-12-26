/* The night sky on the home page: stars that stay clear of the text. Beside the text, some of them join up, one drawing after the other:
   a message arrives, it becomes a document, the document serves a home, and the leaf of the company grows.   stars(canvas, { still }) -> { size, draw } */
window.stars = (cv, { still = false } = {}) => {
  const c = cv.getContext('2d'), mix = (a, b, k) => a + (b - a) * k, cl = v => Math.max(0, Math.min(1, v)), ease = v => (v = cl(v), v * v * (3 - 2 * v)); let W = 0, H = 0, D = 1, all = [], places = [];
  const SHAPES = [
    [[[0, .08], [1, .08], [1, .72], [.48, .72], [.22, 1], [.22, .72], [0, .72], [0, .08]], [[.24, .4], [.5, .4], [.76, .4]]],
    [[[.1, 0], [.66, 0], [.9, .24], [.9, 1], [.1, 1], [.1, 0]], [[.3, .46], [.7, .46]], [[.3, .7], [.56, .7]]],
    [[[0, .48], [.5, 0], [1, .48]], [[.14, .36], [.14, 1], [.86, 1], [.86, .36]], [[.4, 1], [.4, .62], [.62, .62], [.62, 1]]],
    [[[0, 0], [.3, .1], [.46, .36], [.46, 1], [.18, .92], [0, .66], [0, 0]], [[1, .2], [.72, .29], [.56, .52], [.56, 1], [.84, .92], [1, .7], [1, .2]]]];
  /* text: the parts of the picture that stay free, each [left, top, right, bottom]. low: where the sky ends */
  const size = (w, h, d, text, low) => { W = w; H = h; D = d; cv.width = w * d; cv.height = h * d; let n = 7; const r = () => (n = n * 16807 % 2147483647) / 2147483647, x0 = Math.min(...text.map(b => b[0])), x1 = Math.max(...text.map(b => b[2])); all = [];
    for (let i = 0, k = Math.round(w * low / 1500); i < k; i++) { const x = r() * w, y = 78 + (low - 78) * r() ** 1.15, s = r(); if (text.some(b => x > b[0] - 14 && x < b[2] + 14 && y > b[1] - 6 && y < b[3] + 6)) continue; all.push([x, y, .55 + 1.25 * s ** 5, .35 + .6 * r(), r() * 6.3, .5 + r()]) }
    const room = Math.min(x0, w - x1) - 40, a = Math.min(170, room * .62, (low - 120) * .5); places = a < 62 ? [] : [[x0 / 2, .30], [(x1 + w) / 2, .24], [x0 / 2 - room * .06, .42], [(x1 + w) / 2 + room * .04, .36]].map(([x, y]) => [x - a / 2, Math.max(92, 78 + (low - 78) * y - a / 2), a]) };
  const STEP = 8.5, ALL = STEP * 4;
  const draw = t => { c.setTransform(D, 0, 0, D, 0, 0); c.clearRect(0, 0, W, H); for (const [x, y, r, o, p, v] of all) { c.globalAlpha = o * (still ? 1 : .72 + .28 * Math.sin(t * v + p)); c.fillStyle = r > 1.2 ? '#fff4d6' : '#e8f4f2'; c.beginPath(); c.arc(x, y, r, 0, 6.3); c.fill(); if (r > 1.35) { c.globalAlpha *= .16; c.beginPath(); c.arc(x, y, r * 4, 0, 6.3); c.fill() } }
    places.forEach(([X, Y, A], i) => { const u = still ? (i == 3 ? 6 : -1) : ((t - 2 - i * STEP) % ALL + ALL) % ALL; if (t < 2 + i * STEP && !still || u < 0 || u > STEP + 2) return; const gone = 1 - ease((u - STEP) / 2), lines = SHAPES[i], sum = lines.reduce((s, l) => s + l.length - 1, 0); let k = 0; const go = ease(u / 4.2) * sum;
      for (const l of lines) for (let j = 0; j < l.length; j++) { const P = [X + l[j][0] * A, Y + l[j][1] * A], on = cl(go - k + 1); if (on > 0) { c.globalAlpha = .95 * on * gone; c.fillStyle = '#fff4d6'; c.beginPath(); c.arc(P[0], P[1], 1.9, 0, 6.3); c.fill(); c.globalAlpha = .13 * on * gone; c.beginPath(); c.arc(P[0], P[1], 6, 0, 6.3); c.fill() }
        if (j < l.length - 1) { const f = cl(go - k); if (f > 0) { c.globalAlpha = .65 * gone; c.strokeStyle = '#9fe0b2'; c.lineWidth = 1; c.beginPath(); c.moveTo(P[0], P[1]); c.lineTo(mix(P[0], X + l[j + 1][0] * A, f), mix(P[1], Y + l[j + 1][1] * A, f)); c.stroke() } k++ } } }); c.globalAlpha = 1 };
  return { size, draw } };
