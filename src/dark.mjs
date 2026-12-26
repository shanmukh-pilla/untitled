// The dark theme. It is made from style.css: every colour gets a dark counterpart, in the same order and with the same selectors, so a new rule in
// style.css is covered as well. src/assets/dark.css adds what needs its own decision. The browser's or the computer's theme decides which one is used.
const SKIP = /\.(marks|m\d|cols|logos|ramp|light|line\b|lab|only-mark)|#(stage|rooms|film|tower|shapes|packs|days)|:root|\.sw |\.arts|\.unit\b/, PROPS = /^(background(-color|-image)?|color|border(-(top|bottom|left|right|color))?|box-shadow|fill|stroke|outline(-color)?)$/;
const hex = h => { h = h.slice(1); if (h.length < 5) h = [...h].map(c => c + c).join(''); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16) / 255).concat(h.length > 6 ? parseInt(h.slice(6), 16) / 255 : 1) };
const hsl = ([r, g, b]) => { const M = Math.max(r, g, b), m = Math.min(r, g, b), l = (M + m) / 2, d = M - m; return [d ? (M == r ? ((g - b) / d + 6) % 6 : M == g ? (b - r) / d + 2 : (r - g) / d + 4) * 60 : 160, d ? d / (1 - Math.abs(2 * l - 1)) : 0, l] };
const out = (h, s, l, a = 1) => { const f = n => { const k = (n + h / 30) % 12; return Math.round(255 * (l - s * Math.min(l, 1 - l) * Math.max(-1, Math.min(k - 3, 9 - k, 1)))).toString(16).padStart(2, '0') }; return '#' + f(0) + f(8) + f(4) + (a < 1 ? Math.round(a * 255).toString(16).padStart(2, '0') : '') };
const HEX = /#[0-9a-f]{3,8}\b/gi, each = f => v => v.replace(HEX, c => { const q = hex(c); return q[3] ? f(q, c) : c });
const surface = each((q, c) => { const [h, s, l] = hsl(q); if (l < .62 || (l > .98 && q[3] < .4)) return c; return out(h, Math.min(.32, .14 + s * .2), .105 + (1 - l) * .42, q[3]) });
const text = each((q, c) => { const [h, s, l] = hsl(q); return l > .6 ? c : s > .4 && h > 100 && h < 170 && q[1] > .4 ? out(h, .42, .70, q[3]) : out(h, .14, .93 - l * .7, q[3]) });
const edge = each((q, c) => { const [h, , l] = hsl(q); return l > .98 && q[3] < 1 ? c : l < .3 ? out(150, .2, .9, Math.min(1, q[3] * 1.2)) : l > .6 ? out(h, .16, .24, q[3]) : c });
const shadow = v => v.split(/,(?![^(]*\))/).map(p => /^\s*(inset\s+)?0 0 0 /.test(p) || /inset/.test(p) ? edge(p) : each(q => hsl(q)[2] < .3 ? out(0, 0, 0, Math.min(1, q[3] * 1.3)) : out(0, 0, 1, q[3] * .1))(p)).join(',');
const change = (p, v) => p == 'box-shadow' ? shadow(v) : p.startsWith('back') ? surface(v) : p == 'color' ? text(v) : p == 'fill' || p == 'stroke' ? v : edge(v);

export const dark = (css, extra) => { css = css.replace(/\/\*[\s\S]*?\*\//g, ''); let i = 0;
  const block = () => { let o = ''; while (i < css.length) { const a = css.indexOf('{', i), z = css.indexOf('}', i); if (z >= 0 && (a < 0 || z < a)) { i = z + 1; return o } if (a < 0) { i = css.length; return o } const head = css.slice(i, a).trim(); i = a + 1;
      if (head[0] == '@') { const inner = block(); if (/^@media/.test(head) && !/print|reduced-motion/.test(head) && inner) o += `${head}{${inner}}\n`; continue }
      const e = css.indexOf('}', i), body = css.slice(i, e); i = e + 1; if (SKIP.test(head)) continue;
      const d = body.split(/;(?![^(]*\))/).map(x => x.trim()).filter(Boolean).map(x => { const k = x.indexOf(':'); return [x.slice(0, k).trim(), x.slice(k + 1).trim()] }).filter(([p]) => PROPS.test(p)).map(([p, v]) => `${p}:${change(p, v)}`); if (d.length) o += `${head}{${d.join(';')}}` } return o };
  return `\n/* Dark theme, made by src/dark.mjs */\n@media screen and (prefers-color-scheme:dark){\n${block()}\n${extra}\n}\n` };
