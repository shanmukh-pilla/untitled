/* The night sky on the home page: quiet stars that stay clear of the text.   stars(canvas, { still }) -> { size, draw } */
window.stars = (cv, { still = false } = {}) => {
  const c = cv.getContext('2d'); let W = 0, H = 0, D = 1, all = [];
  /* text: the parts of the picture that stay free, each [left, top, right, bottom]. low: where the sky ends */
  const size = (w, h, d, text, low) => { W = w; H = h; D = d; cv.width = w * d; cv.height = h * d; let n = 7; const r = () => (n = n * 16807 % 2147483647) / 2147483647; all = [];
    for (let i = 0, k = Math.round(w * low / 1500); i < k; i++) { const x = r() * w, y = 78 + (low - 78) * r() ** 1.15, s = r(); if (text.some(b => x > b[0] - 14 && x < b[2] + 14 && y > b[1] - 6 && y < b[3] + 6)) continue; all.push([x, y, .55 + 1.25 * s ** 5, .35 + .6 * r(), r() * 6.3, .5 + r()]) } };
  const draw = t => { c.setTransform(D, 0, 0, D, 0, 0); c.clearRect(0, 0, W, H); for (const [x, y, r, o, p, v] of all) { c.globalAlpha = o * (still ? 1 : .72 + .28 * Math.sin(t * v + p)); c.fillStyle = r > 1.2 ? '#fff4d6' : '#e8f4f2'; c.beginPath(); c.arc(x, y, r, 0, 6.3); c.fill(); if (r > 1.35) { c.globalAlpha *= .16; c.beginPath(); c.arc(x, y, r * 4, 0, 6.3); c.fill() } } c.globalAlpha = 1 };
  return { size, draw } };
