// node tools/images.js [--new]  - (--new: only the covers that are missing) icons, launch screens and lock-screen covers, drawn from art.js. Run again when programmes change.
const {chromium} = require('playwright'), fs = require('fs'), path = require('path'), D = path.join(__dirname, '..');
// iPhone sizes in points @ scale
const PHONES = [[375, 667, 2], [375, 812, 3], [390, 844, 3], [393, 852, 3], [402, 874, 3], [414, 896, 2], [414, 896, 3], [420, 912, 3], [428, 926, 3], [430, 932, 3], [440, 956, 3]];
(async () => {
  const b = await chromium.launch(), p = await b.newPage(), file = f => fs.readFileSync(path.join(D, f), 'utf8');
  const css = file('style.css').replace(/url\((fonts\/[^)]+)\)/g, (_, f) => `url(data:font/woff2;base64,${fs.readFileSync(path.join(D, f)).toString('base64')})`);
  await p.setContent(`<html lang="ar" dir="rtl"><style>${css} body{min-height:0;overflow:hidden}</style><body></body></html>`);
  await p.addScriptTag({content: `const esc = s => s;` + file('data.js') + ';' + ['maghamsi', 'nabulsi', 'shaarawi', 'ayman'].map(f => file(f + '.js')).join(';') + ';' + file('art.js').replace("'use strict';", '') + `;
    // the app's mark: a record on the turntable, play sign on its label
    window.mark = (w, h, size, dx) => { document.body.innerHTML = '<div style="width:' + w + 'px;height:' + h + 'px;display:grid;place-items:center;background:#fdfaf0"><div style="width:' + size + 'px;translate:' + dx + 'px ' + size * -.03 + 'px">' + table(PROGRAMS.find(p => p.id === 'sira')) + '</div></div>';
      const l = document.querySelector('.lab'); l.style.cssText = 'width:44%;display:grid;grid-template-rows:none;place-items:center;padding:0;animation:none'; l.innerHTML = '<svg viewBox="0 0 24 24" style="width:58%;height:58%"><path d="M8 5.500v13L18.500 12z" stroke="#fff" stroke-width="1.500" stroke-linejoin="round"/></svg>'; document.querySelector('.swing').style.transition = 'none'; aim(document.querySelector('.tt'), .25); };
    window.lock = id => { const p = PROGRAMS.find(p => p.id === id); document.body.innerHTML = '<div style="' + paintOf(p) + ';width:512px;height:512px;background:var(--c);color:var(--i);position:relative;overflow:hidden"><b style="position:absolute;inset:34px 40px auto;font-size:' + (p.title.length > 22 ? 50 : 62) + 'px;line-height:1.35">' + p.title + '</b><div style="position:absolute;left:-96px;bottom:-130px">' + disc(p).replace('#141414"', '#141414" stroke="#0003"').replace('fill="' + styleOf(p).c + '"', 'fill="#fdfaf0"') + '</div></div>'; document.querySelector('.disc').style.cssText = 'width:380px;height:380px'; };`});
  const snap = async (f, w, h, js) => { await p.setViewportSize({width: w, height: h}); await p.evaluate(js); await p.evaluate(() => document.fonts.ready); await p.screenshot({path: path.join(D, f)}); };
  const fresh = process.argv.includes('--new');
  if (!fresh) for (const [f, s, k] of [['180', 180, .9], ['192', 192, .9], ['512', 512, .9], ['maskable', 512, .74]]) await snap(`icons/${f}.png`, s, s, `mark(${s},${s},${s * k},${s * k * -.03})`);
  if (!fresh) for (const f of fs.readdirSync(D + '/splash')) fs.unlinkSync(D + '/splash/' + f);
  if (!fresh) for (const [w, h, k] of PHONES) await snap(`splash/${w * k}x${h * k}.png`, w * k, h * k, `mark(${w * k},${h * k},${w * k * .62},0)`);
  if (!fresh) for (const f of fs.readdirSync(D + '/covers')) fs.unlinkSync(D + '/covers/' + f);
  for (const id of await p.evaluate('PROGRAMS.map(p => p.id)')) if (!fresh || !fs.existsSync(`${D}/covers/${id}.png`)) await snap(`covers/${id}.png`, 512, 512, `lock('${id}')`);
  await b.close();
  const h = D + '/index.html', tags = PHONES.map(([w, H, k]) => `<link rel="apple-touch-startup-image" media="(device-width:${w}px) and (device-height:${H}px) and (-webkit-device-pixel-ratio:${k})" href="splash/${w * k}x${H * k}.png">`).join('\n');
  fs.writeFileSync(h, fs.readFileSync(h, 'utf8').replace(/<!--SPLASH-->(\n<link rel="apple-touch-startup-image".*)*/, '<!--SPLASH-->\n' + tags));
})();
