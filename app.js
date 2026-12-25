'use strict';
/* PROGRAMS (data.js, then the other sheikhs' files add their own): [{id,by?:sheikh,title,cat,desc,topics:[],eps:[{v:key,t:title,d:seconds,a?:'item/file' on archive.org (left out when v names it),
   n?:original number,s?:section}]}]
   v is a YouTube id, or 'ia:item/file' when the episode exists only on archive.org.
   Progress is stored per video id, so regrouping programs later never loses it. Never rename KEY. */
const KEY = 'kamali.progress.v1', SET = 'kamali.settings.v1';
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const load = k => { try { return JSON.parse(localStorage.getItem(k)) || {}; } catch { return {}; } };
let prog = load(KEY), set = load(SET);
const store = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { say('تعذّر حفظ الموضع: التخزين معطّل في هذا المتصفح.'); } };
// Another open tab may have saved other episodes: merge, writing only this one.
function put(v, patch) { prog = {...prog, ...load(KEY)}; prog[v] = {...prog[v], ...patch, ts: Date.now()}; store(KEY, prog); }
window.addEventListener('storage', e => { if (e.key === KEY) { prog = load(KEY); render(); } });

const fmt = s => { s = Math.max(0, Math.floor(s || 0)); const h = s/3600|0, m = (s%3600)/60|0, x = String(s%60).padStart(2,'0'); return h ? `${h}:${String(m).padStart(2,'0')}:${x}` : `${m}:${x}`; };
const long = s => { const h = Math.floor(s/3600), m = Math.round(s%3600/60); return h ? `${h} س ${m ? m + ' د' : ''}` : `${m} د`; };
const count = n => n === 1 ? 'حلقة واحدة' : n === 2 ? 'حلقتان' : n % 100 >= 3 && n % 100 <= 10 ? `${n} حلقات` : `${n} حلقة`;
const norm = s => s.replace(/[\u064B-\u0652\u0640]/g,'').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').toLowerCase();
const byV = new Map(); PROGRAMS.forEach(p => p.eps.forEach((e, i) => { if (!e.a && e.v.startsWith('ia:')) e.a = e.v.slice(3); byV.set(e.v, {p, e, i}); }));
const isYT = e => !e.v.startsWith('ia:'), numOf = (e, i) => e.n || i + 1;
const audioUrl = e => 'https://archive.org/download/' + e.a.split('/').map(encodeURIComponent).join('/');
const snd = e => !!e.a && !/\.mp4$/i.test(e.a); // plays behind a locked screen: an iPhone stops anything that carries a picture, an mp4 too
const isDone = e => !!prog[e.v]?.done;

/* Someone is putting the whole channel on archive.org as mp3, newest first. Once a day the phone asks which of the
   episodes still marked "video" have arrived and plays those as audio from then on. Same episode key, so places stay. */
const NEWA = 'kamali.audio.v1', SRC = 'saeed-alkamli-videos', extra = load(NEWA);
const adopt = () => { for (const v in extra.m) { const e = byV.get(v)?.e; if (e && !e.a) e.a = SRC + '/' + extra.m[v]; } };
adopt();
async function lookForAudio() {
  if (Date.now() - (extra.ts || 0) < 20 * 36e5 || !PROGRAMS.some(p => p.eps.some(e => !e.a))) return;
  const {result} = await (await fetch(`https://archive.org/metadata/${SRC}/files`)).json(), m = {}; if (!Array.isArray(result)) return;
  for (const f of result) { const v = f.name?.match(/^mp3\/\d+ ([\w-]{11}) \[.*\.mp3$/)?.[1], e = byV.get(v)?.e; if (e && (!e.a || extra.m?.[v]) && Math.abs(f.length - e.d) <= 5) m[v] = f.name; }
  const n = Object.keys(m).filter(v => !byV.get(v).e.a).length; extra.m = m; extra.ts = Date.now();
  try { localStorage.setItem(NEWA, JSON.stringify(extra)); } catch {}
  adopt(); if (n && tab() !== 'search') { const y = scrollY; render(); scrollTo(0, y); }
}

/* ---------- views ---------- */
let q = '', cat = '', who = ''; // who: the sheikh a search is limited to
const CLIPS = 'مقاطع قصيرة', mine = id => PROGRAMS.filter(p => !id || byOf(p).id === id), catsOf = id => [...new Set(mine(id).map(p => p.cat))];
const chosen = () => SHEIKHS.find(s => s.id === set.by) || SHEIKHS[0];
const pick = (on, all) => `<div class="who" role="group" aria-label="الشيخ">${[...(all ? [{id: '', name: 'الكل'}] : []), ...SHEIKHS].map(s => `<button data-by="${s.id}" aria-pressed="${s.id === on}" aria-label="${esc(s.name)}">${esc(s.short || s.name)}</button>`).join('')}</div>`;
const route = () => { const m = location.hash.match(/^#p-(.+)$/); return m && PROGRAMS.find(p => p.id === decodeURIComponent(m[1])); };
const tab = () => ['search', 'me'].find(t => location.hash === '#' + t) || 'home';
const doneIn = p => p.eps.filter(isDone).length, isClip = p => p.cat === CLIPS;
const ICON = {play: '<svg viewBox="0 0 24 24"><path d="M7 4.500v15l13-7.500z"/></svg>', pause: '<svg viewBox="0 0 24 24"><path d="M6 5h4v14H6zM14 5h4v14h-4z"/></svg>',
  tick: '<svg viewBox="0 0 24 24"><path d="M9.500 17.500 4 12l1.500-1.500 4 4 9-9L20 7z"/></svg>', back: '<svg viewBox="0 0 24 24"><path d="m15.500 12-8 8L6 18.500l6.500-6.500L6 5.500 7.500 4z"/></svg>'};

function album(p, track) {
  const d = doneIn(p), n = p.eps.length, all = d === n, single = isClip(p) && !track;
  return `<a class="alb ${single ? 'single' : ''} ${all ? 'all' : ''} ${now?.p === p ? 'cur' : ''}" href="#p-${esc(p.id)}" data-p="${esc(p.id)}">${single ? disc(p) + `<b>${esc(p.title)}</b>` : sleeve(p)}
    <small class="num">${all ? 'أنهيته' : d ? `أنهيت ${d} من ${n}` : count(n)}</small>${track ? `<span class="track"><i style="width:${d / n * 100}%"></i></span>` : ''}</a>`;
}
const tag = p => who ? '' : esc(byOf(p).name) + ' · ';
const rowOf = p => `<a class="row" href="#p-${esc(p.id)}" data-p="${esc(p.id)}">${disc(p)}<span><b>${esc(p.title)}</b><small>${tag(p)}${esc(p.desc)}</small></span></a>`;
function epRow({p, e, i}, other) { // other: listed outside its programme, so show its cover
  const s = prog[e.v] || {}, dur = s.d || e.d || 0, on = now && now.e.v === e.v;
  const sub = s.p > 0 ? `وصلت ${fmt(s.p)} من ${fmt(dur)}` : s.done ? `أنهيتها · ${fmt(dur)}` : fmt(dur);
  return `<li class="ep ${s.done ? 'done' : ''} ${on ? 'now' : ''} ${other ? 'cvd' : ''}" data-row="${esc(e.v)}"><button class="play" data-v="${esc(e.v)}"><span class="n num">${other ? disc(p) : on ? '<span class="eq"><i></i><i></i><i></i></span>' : numOf(e, i)}</span>
    <span class="body"><span class="t">${esc(e.t)}</span>${other ? `<span class="mut">${tab() === 'search' && !route() ? tag(p) : ''}${esc(p.title)}</span>` : ''}<span class="mut num">${sub}${snd(e) ? '' : '<span class="vid">فيديو</span>'}</span>
    ${s.p > 0 && dur ? `<span class="track"><i style="width:${Math.min(100, s.p/dur*100)}%"></i></span>` : ''}</span></button>
    <button class="mark" data-mark="${esc(e.v)}" aria-pressed="${!!s.done}" aria-label="علّمها كمنتهية">${ICON.tick}</button></li>`;
}
const recent = () => Object.entries(prog).filter(([v, s]) => s.p > 0 && byV.has(v)).sort((a, b) => (b[1].ts || 0) - (a[1].ts || 0)).map(([v]) => byV.get(v));
const standalone = navigator.standalone || matchMedia('(display-mode:standalone)').matches;
const iphone = /iPhone|iPad/.test(navigator.userAgent);

function home() {
  const by = chosen(), rec = recent().filter(r => byOf(r.p) === by), first = PROGRAMS.find(p => p.id === by.first), x = (now && byOf(now.p) === by ? now : 0) || rec[0] || byV.get(nextUp(first).v);
  const more = rec.filter(r => r.e !== x.e).slice(0, 5);
  return {x, h: `<section class="hero" id="hero">${pick(by.id)}${table(x.p, numOf(x.e, x.i))}<div class="bt"><p>${esc(x.p.title)} · الحلقة ${numOf(x.e, x.i)}</p><h1>${esc(x.e.t)}</h1>
      <button class="pill num" data-hero="${esc(x.e.v)}"></button></div></section>
    ${!standalone && iphone && !set.tip ? `<div class="tip"><b>اجعلها تطبيقًا على شاشتك</b><p class="mut">من سفاري: زر المشاركة، ثم «إضافة إلى الشاشة الرئيسية». ابدأ الاستماع من الأيقونة، فتقدّمك يُحفظ فيها.</p><button data-tip>فهمت</button></div>` : ''}
    ${more.length ? `<h2>أكمل الاستماع</h2><ul class="list">${more.map(r => epRow(r, true)).join('')}</ul>` : ''}
    ${catsOf(by.id).map(c => { const l = mine(by.id).filter(p => p.cat === c); return `<h2>${esc(c)}${l.length > 6 ? `<button class="num" data-all="${esc(c)}">الكل ${l.length}</button>` : ''}</h2><div class="shelf">${l.map(p => album(p)).join('')}</div>`; }).join('')}`};
}
function heroState() { // the hero follows the player without rebuilding the page
  const b = document.querySelector('[data-hero]'); if (!b) return; const x = byV.get(b.dataset.hero), s = prog[x.e.v] || {}, on = now?.e === x.e && playing;
  const at = now?.e === x.e && now.armed ? engine.time() : s.p || 0; aim($('hero').querySelector('.tt'), at > 0 || on ? at / (s.d || x.e.d || 1) : null);
  const h = on ? ICON.pause + 'إيقاف مؤقت' : ICON.play + (s.p > 0 ? `أكمل من ${fmt(s.p)}` : 'ابدأ الاستماع'); if (b._h !== h) b.innerHTML = b._h = h;
}
function results() {
  const words = norm(q).split(/\s+/).filter(Boolean), hit = s => words.every(w => norm(s).includes(w));
  const ps = mine(who).filter(p => (!cat || p.cat === cat) && (!words.length || hit(p.title + ' ' + p.desc)));
  if (!words.length && !cat) return pick(who, true) + `<div class="cats">${catsOf(who).map((c, k) => { const l = mine(who).filter(p => p.cat === c), p = l[k % 2] || l[0]; return `<button data-cat="${esc(c)}" style="${paintOf(p)}">${disc(p)}<span>${esc(c)}</span></button>`; }).join('')}</div>`;
  let h = pick(who, true) + (cat ? `<div class="chips"><button class="on" data-cat="">${esc(cat)} ×</button></div>` : '');
  if (!words.length) return h + ps.map(rowOf).join('');
  const es = [...byV.values()].filter(x => (!who || byOf(x.p).id === who) && (!cat || x.p.cat === cat) && hit(x.e.t));
  if (ps.length) h += `<h2>البرامج</h2>${ps.map(rowOf).join('')}`;
  if (es.length) h += `<h2>الحلقات</h2><ul class="list">${es.slice(0, 60).map(x => epRow(x, true)).join('')}</ul>`;
  if (es.length > 60) h += `<p class="mut num">يظهر أول 60 من ${es.length}. أضف كلمة لتضييق البحث.</p>`;
  return ps.length || es.length ? h : h + '<p class="empty">لا توجد نتيجة. جرّب كلمة أخرى.</p>';
}
function me() {
  const xs = [...byV.values()].filter(x => prog[x.e.v]), fin = xs.filter(x => isDone(x.e)).length;
  const secs = xs.reduce((s, x) => s + (isDone(x.e) ? prog[x.e.v].d || x.e.d : prog[x.e.v].p || 0), 0);
  const ps = [...new Set(xs.filter(x => isDone(x.e) || prog[x.e.v].p > 0).map(x => x.p))].sort((a, b) => doneIn(b) / b.eps.length - doneIn(a) / a.eps.length);
  return `<div class="page"><h1>تقدّمي</h1><div class="big num"><div><b>${fin}</b>${fin > 2 && fin < 11 ? 'حلقات' : 'حلقة'} أنهيتها</div><div><b>${secs < 3600 ? Math.round(secs / 60) : Math.floor(secs / 3600)}</b>${secs < 3600 ? 'دقيقة' : 'ساعة'} استماع</div></div>
    ${ps.length ? `<h2>أسطواناتك</h2><div class="wall">${ps.map(p => album(p, true)).join('')}</div>` : '<p class="mut">تظهر هنا البرامج التي بدأتها.</p>'}
    <button class="line" data-night aria-pressed="${!!set.night}">${set.night ? 'الوضع النهاري' : 'الوضع الليلي'}</button><button class="line" data-bak>نقل التقدّم إلى جهاز آخر</button>
    <p class="mut foot">الحلقات ملفات صوتية من أرشيف الإنترنت، وتعمل والشاشة مغلقة. أما المعلّمة بكلمة «فيديو» فيوقفها الآيفون عند قفل الشاشة، ومعظمها من يوتيوب. ويبحث التطبيق كل يوم عن نسخ صوتية لدروس الشيخ الكملي منها. التطبيق شخصي وغير رسمي.</p></div>`;
}
// the chosen sheikh stays in view in the switch
const mid = () => document.querySelectorAll('.who [aria-pressed=true]').forEach(b => { const w = b.parentElement; w.scrollLeft += b.getBoundingClientRect().left + b.offsetWidth / 2 - w.getBoundingClientRect().left - w.offsetWidth / 2; });
function render() {
  const p = route(), app = $('app'), t = tab();
  document.querySelectorAll('#tabs a').forEach(a => { const on = !p && a.dataset.tab === t; a.classList.toggle('on', on); on ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'); });
  if (p) {
    const nx = nextUp(p), s = prog[nx.v], no = numOf(nx, p.eps.indexOf(nx)), n = p.eps.length, au = p.eps.filter(snd).length;
    app.innerHTML = `<section class="top"><button class="ib back" data-back aria-label="رجوع">${ICON.back}</button>${table(p)}<h1>${esc(p.title)}</h1>
        <p class="mut num">${count(n)} · ${long(p.eps.reduce((a, e) => a + e.d, 0))}${doneIn(p) ? ` · أنهيت ${doneIn(p)}` : ''}</p>
        <button class="pill num" data-v="${esc(nx.v)}">${ICON.play}${s?.p > 0 ? `أكمل الحلقة ${no} من ${fmt(s.p)}` : `شغّل الحلقة ${no}`}</button></section>
      <p class="about">${esc(p.about || p.desc)}</p>
      ${p.topics?.length ? `<details class="sec"><summary><b>محتويات البرنامج</b></summary><ul class="topics">${p.topics.map(t => `<li>${esc(t)}</li>`).join('')}</ul></details>` : ''}
      ${au && au < n ? `<div class="chips num"><button data-only="" class="${set.only ? '' : 'on'}" aria-pressed="${!set.only}">الكل ${n}</button><button data-only="1" class="${set.only ? 'on' : ''}" aria-pressed="${!!set.only}">تعمل والشاشة مغلقة ${au}</button></div>` : ''}
      <h2>الحلقات</h2>${episodes(p, nx)}`;
  } else if (t === 'search') {
    if (!$('res')) app.innerHTML = '<div class="page"><h1>ابحث</h1><input class="search" id="q" type="search" enterkeyhint="search" placeholder="برنامج أو حلقة أو كلمة" aria-label="بحث"><div id="res"></div></div>';
    if ($('q').value !== q) $('q').value = q; $('res').innerHTML = results();
  } else if (t === 'me') app.innerHTML = me();
  else { app.innerHTML = home().h; heroState(); }
  mid();
  document.title = p ? p.title : 'الكملي'; tint();
}
// Night look: chosen by hand, or on while the sleep timer runs.
function tint() {
  document.documentElement.classList.toggle('night', !!(set.night || timer)); document.querySelector('meta[name=theme-color]').content = set.night || timer ? '#171512' : '#fdfaf0';
}
const shown = p => set.only && p.eps.some(snd) ? p.eps.filter(snd) : p.eps; // the "screen off" filter also decides what plays next
const opened = new Set(); // sections the listener opened or closed by hand
function episodes(p, nx) {
  const rows = shown(p).map(e => { const i = p.eps.indexOf(e); return {e, i, h: epRow({p, e, i})}; }), ol = r => `<ol class="list">${r.map(x => x.h).join('')}</ol>`;
  if (!p.eps[0].s) return ol(rows);
  const g = new Map(); rows.forEach(x => g.set(x.e.s, [...(g.get(x.e.s) || []), x]));
  return [...g].map(([s, r]) => {
    const d = r.filter(x => isDone(x.e)).length, k = p.id + '/' + s, on = r.some(x => x.e === nx || x.e.v === now?.e.v);
    return `<details class="sec ${d === r.length ? 'done' : ''}" data-k="${esc(k)}" ${on !== opened.has(k) ? 'open' : ''}><summary><b>${esc(s)}</b><span class="mut num">${d ? `أنهيت ${d} من ${r.length}` : `${count(r.length)}`}</span></summary>${on !== opened.has(k) ? ol(r) : ''}</details>`;
  }).join('');
}
// The most recently heard unfinished episode, else the first one not finished.
function nextUp(p) {
  const part = p.eps.filter(e => prog[e.v]?.p > 0).sort((a, b) => (prog[b.v].ts || 0) - (prog[a.v].ts || 0))[0];
  return part || p.eps.find(e => !isDone(e)) || p.eps[0];
}
function refreshRow(v) { // cheap update while playing, keeps focus and scroll
  document.querySelectorAll(`[data-row="${CSS.escape(v)}"]`).forEach(li => {
    const x = byV.get(v), t = document.createElement('ul'); t.innerHTML = epRow(x, li.classList.contains('cvd'));
    const a = document.activeElement, sel = li.contains(a) ? (a.dataset.mark ? '.mark' : '.play') : 0;
    const n = t.firstElementChild; li.replaceWith(n); if (sel) n.querySelector(sel).focus();
  });
}
document.addEventListener('click', ev => { const s = ev.target.closest('summary')?.parentElement, k = s?.dataset.k; if (!k) return; opened.has(k) ? opened.delete(k) : opened.add(k);
  if (!s.querySelector('ol')) { const p = route(), f = document.createElement('div'); f.innerHTML = episodes(p, nextUp(p)); s.append(f.querySelector(`[data-k="${CSS.escape(k)}"] ol`)); } }); // a long series is drawn section by section
const scrolls = {}; let here = location.hash || '#home', went = 0;
document.addEventListener('click', ev => {
  const b = ev.target.closest('button'); if (!b) return; const d = b.dataset;
  if ('back' in d) went ? history.back() : location.hash = '#home';
  else if ('by' in d) { if (tab() === 'search') { who = d.by; if (!catsOf(who).includes(cat)) cat = ''; $('res').innerHTML = results(); mid(); } else { set.by = d.by; store(SET, set); render(); scrollTo(0, 0); } }
  else if ('all' in d) { cat = d.all; who = chosen().id; q = ''; scrolls['#search'] = 0; location.hash = '#search'; }
  else if ('cat' in d) { cat = d.cat; render(); scrollTo(0, 0); }
  else if ('only' in d) { set.only = d.only; store(SET, set); render(); edges(); }
  else if ('tip' in d) { set.tip = 1; store(SET, set); render(); }
  else if ('night' in d) { set.night = set.night ? 0 : 1; store(SET, set); render(); }
  else if ('bak' in d) { $('code').value = ''; $('bmsg').textContent = ''; $('bak').showModal(); }
  else if (d.v || d.hero) { const v = d.v || d.hero; now && engine && now.e.v === v ? toggle() : play(v); if (now.e.v === v && engine === YTE) sheet(true); }
  else if (d.mark) mark(d.mark);
});
function mark(v) { const done = !isDone({v}); put(v, done ? {done: 1, p: 0} : {done: 0}); if (now?.e.v === v) { now.marked = done; finState(); } render(); }
document.addEventListener('input', e => { if (e.target.id === 'q') { q = e.target.value; $('res').innerHTML = results(); } });
addEventListener('scroll', () => { scrolls[here] = scrollY; }, {passive: true});
document.querySelectorAll('#tabs a').forEach(a => { a.onclick = () => { if (a.hash === (location.hash || '#home')) { if (a.hash === '#search') { cat = who = ''; render(); } scrollTo({top: 0, behavior: 'smooth'}); } else scrolls[a.hash] ||= 0; if (a.dataset.tab === 'search') cat = who = ''; }; });
addEventListener('hashchange', () => { const y = scrolls[location.hash] || 0, prog = route(); here = location.hash || '#home'; went++; render(); scrollTo(0, prog ? 0 : y); if (prog && prog.eps.some(e => !e.a)) ytLoad().catch(() => {}); });

/* ---------- playback engines: YouTube, or a plain audio file when an episode has one ---------- */
const audio = new Audio(); audio.preload = 'auto';
let yt, ytReady, engine = null, now = null, playing = false, timer = 0; // timer: 0 | 'end' | timestamp
let sayT; const say = (t, ms = 9000) => { clearTimeout(sayT); $('msg').hidden = !t; $('msg').innerHTML = t || ''; if (t) sayT = setTimeout(() => say(''), ms); };
const wait = on => document.body.classList.toggle('wait', on);
function ytLoad() {
  return ytReady ||= new Promise((ok, no) => {
    window.onYouTubeIframeAPIReady = () => {
      const el = document.createElement('div'); $('screen').replaceChildren(el);
      yt = new YT.Player(el, {width: '100%', height: '100%', playerVars: {playsinline: 1, controls: 0, rel: 0, disablekb: 1, origin: location.origin},
        events: {onReady: () => ok(yt), onStateChange: e => engine === YTE && onYT(e.data), onError: e => engine === YTE && ytError(e.data)}});
    };
    const s = document.createElement('script'); s.src = 'https://www.youtube.com/iframe_api';
    s.onerror = () => { ytReady = null; no(); }; document.head.append(s);
  });
}
const YTE = {
  open: async (e, at) => { const y = await ytLoad(); if (now?.e !== e) return; y.loadVideoById({videoId: e.v, startSeconds: at}); },
  play: () => yt?.playVideo(), pause: () => yt?.pauseVideo(), seek: t => yt?.seekTo(t, true),
  time: () => yt?.getCurrentTime?.() || 0, dur: () => yt?.getDuration?.() || 0,
  id: () => yt?.getVideoData?.()?.video_id, rate: r => yt?.setPlaybackRate?.(r), vol: v => yt?.setVolume?.(v * 100)
};
const AUE = {
  open: async (e, at) => {
    audio.src = audioUrl(e);
    audio.onloadedmetadata = () => { audio.defaultPlaybackRate = audio.playbackRate = set.rate || 1; if (at) audio.currentTime = at; }; await audio.play().catch(() => {}); /* a real failure arrives in audio.onerror */ },
  play: () => audio.play(), pause: () => audio.pause(), seek: t => { audio.currentTime = t; },
  time: () => audio.currentTime, dur: () => audio.duration || 0, id: () => now?.e.v, rate: r => { audio.playbackRate = r; }, vol: v => { audio.volume = v; }
};
function onYT(st) {
  if (st === 3) wait(true); else wait(false);
  if (st === 1) { say(''); YTE.rate(set.rate || 1); setPlaying(true); } else if (st === 2) { setPlaying(false); save(); } else if (st === 0) ended();
}
function ytError(c) {
  const v = now?.e.v; setPlaying(false); wait(false);
  say((c === 100 ? 'هذه الحلقة محذوفة أو خاصة.' : 'يوتيوب لا يسمح بتشغيل هذه الحلقة هنا.') + ` <a href="https://www.youtube.com/watch?v=${encodeURIComponent(v)}" target="_blank" rel="noopener">افتحها في يوتيوب</a>`);
}
audio.onplay = () => engine === AUE && setPlaying(true);
audio.onpause = () => { if (engine === AUE) { setPlaying(false); save(); } };
audio.onended = () => engine === AUE && ended();
audio.onerror = () => {
  if (engine !== AUE || !audio.getAttribute('src')) return;
  now.at = now.armed ? audio.currentTime || resumeAt(now.e) : now.at; now.armed = false; setPlaying(false);
  if (isYT(now.e)) { engine = YTE; stage(); start(now.at); }
  else { engine = null; wait(false); say('تعذّر تشغيل الملف الصوتي. تحقق من الإنترنت ثم اضغط زر التشغيل.'); }
};
audio.onwaiting = () => engine === AUE && wait(true);
audio.onplaying = () => engine === AUE && wait(false);
audio.ontimeupdate = () => engine === AUE && tick(); // keeps the timer and saving alive behind a locked screen

const resumeAt = e => prog[e.v]?.p || 0;
function play(v) {
  const x = byV.get(v); if (!x) return;
  save(); engine?.pause(); setPlaying(false);
  const old = now; now = {...x, armed: false, at: resumeAt(x.e), t0: Date.now(), tries: 0};
  engine = x.e.a ? AUE : YTE; say(''); set.last = v; set.by = byOf(x.p).id; store(SET, set); face(); wait(true);
  if (old) refreshRow(old.e.v); refreshRow(v); media(); start(now.at);
  if (tab() === 'home' && !route()) { const y = scrollY; render(); scrollTo(0, y); } else tint();
  if (engine === YTE) setTimeout(() => { if (now?.e.v === v && !playing && !$('screen').hidden && engine === YTE && now.t0 && !now.armed) { wait(false); say('إن لم تبدأ الحلقة فاضغط على الفيديو نفسه مرة واحدة.'); } }, 5000);
}
function face() { // everything that names the current episode
  const {p, e, i} = now; $('mini').hidden = false; $('mt').textContent = $('pt').textContent = e.t; $('ms').textContent = p.title; $('goto').textContent = p.title;
  $('ps').textContent = `الحلقة ${numOf(e, i)}` + (p.eps[0].s ? ` · ${e.s}` : ''); $('mart').innerHTML = disc(p);
  stage(); edges(); finState(); paint(now.at, prog[e.v]?.d || e.d || 0);
}
function stage() {
  const yt = engine === YTE; $('screen').hidden = !yt; $('stage').innerHTML = yt ? '<div class="room"></div>' : table(now.p, numOf(now.e, now.i)); place();
}
const beside = n => { // behind a locked screen only audio can start, so a video episode is passed over (and stays unheard in the list)
  let l = shown(now.p), k = l.indexOf(now.e); if (k < 0) { l = now.p.eps; k = now.i; }
  do k += n; while (document.hidden && l[k] && !snd(l[k])); return l[k];
};
const edges = () => { if (!now) return; $('prev').disabled = !beside(-1); $('next').disabled = !beside(1); };
const finState = () => $('fin').setAttribute('aria-pressed', !!prog[now.e.v]?.done);
function start(at) { engine.vol(1); engine.open(now.e, at).catch(() => { engine = null; wait(false); say('تعذّر الاتصال بيوتيوب. تحقق من الإنترنت ثم اضغط زر التشغيل.'); }); }
function toggle() { if (!now) return; if (playing) engine.pause(); else if (!engine) play(now.e.v); else { engine.vol(1); engine.play(); } }

/* Saving. A freshly opened episode reports 0 (or the previous episode's time) until its seek lands,
   so nothing is written until the reported time has reached the resume point: a saved place is never overwritten by 0. */
function sample() {
  if (!now || !engine || engine.id() !== now.e.v) return null;
  const t = engine.time(), d = engine.dur();
  if (!now.armed) { if (playing && d && Math.abs(t - now.at) < 8) now.armed = true;
    else { // the seek to the saved place did not land (Safari can drop one made too early): ask again
      if (playing && d && now.tries < 5 && Date.now() - now.t0 > 2500 * (now.tries + 1)) { now.tries++; engine.seek(now.at); }
      return null;
    } }
  return {t, d};
}
function save() {
  const s = sample(); if (!s || s.t < 1) return;
  if (s.d && s.d - s.t < Math.min(20, s.d * .03)) return finish();
  put(now.e.v, {p: Math.floor(s.t), d: Math.floor(s.d), ts: Date.now()});
}
function finish() { put(now.e.v, {done: 1, p: 0, d: Math.floor(engine.dur()) || prog[now.e.v]?.d, ts: Date.now()}); }
function ended() {
  if (!now || !now.armed) return;
  finish(); now.armed = false; now.at = 0; setPlaying(false); refreshRow(now.e.v);
  if (timer === 'end') return setTimer(0);
  finState(); const n = beside(1); if (n) play(n.v);
}
function seek(t) { if (!now || !engine) return; const d = engine.dur() || prog[now.e.v]?.d || 0; t = Math.max(0, d ? Math.min(d - 1, t) : t); if (!now.armed) now.at = t; engine.seek(t); paint(t, d); if (now.armed) put(now.e.v, {p: Math.floor(t), ts: Date.now()}); }

let drag = false, lastSave = 0;
function paint(t, d) {
  const f = d ? Math.min(1, t / d) : 0, r = $('rng');
  if (!drag) { r.max = Math.max(1, Math.floor(d)); r.value = t; $('cur').textContent = fmt(t); r.style.setProperty('--f', f * 100 + '%'); }
  $('dur').textContent = fmt(d); r.setAttribute('aria-valuetext', `${fmt(t)} من ${fmt(d)}`); $('mbar').style.transform = `scaleX(${f})`;
  aim($('stage').querySelector('.tt'), t > 0 || playing ? f : null);
}
function setPlaying(p) {
  playing = p; for (const b of [$('pp'), $('mpp')]) { b.innerHTML = p ? ICON.pause : ICON.play; b.setAttribute('aria-label', p ? 'إيقاف مؤقت' : 'تشغيل'); }
  document.body.classList.toggle('playing', p); if (p) wait(false); if ('mediaSession' in navigator) navigator.mediaSession.playbackState = p ? 'playing' : 'paused'; heroState();
}
function tick() {
  tickTimer(); if (!playing) return; const s = sample(); if (!s) return;
  paint(s.t, s.d); if (Date.now() - lastSave > 3000) { lastSave = Date.now(); save(); refreshRow(now.e.v); heroState(); position(s); }
}
setInterval(tick, 500);
addEventListener('pagehide', save); document.addEventListener('visibilitychange', () => document.hidden ? save() : edges());

$('pp').onclick = $('mpp').onclick = toggle; $('b15').onclick = () => seek((engine?.time() || now.at) - 15); $('f15').onclick = () => seek((engine?.time() || now.at) + 15);
$('prev').onclick = () => { const e = beside(-1); e && play(e.v); }; $('next').onclick = () => { const e = beside(1); e && play(e.v); };
$('rng').oninput = e => { drag = true; const v = +e.target.value; $('cur').textContent = fmt(v); e.target.style.setProperty('--f', v / e.target.max * 100 + '%'); };
$('rng').onchange = e => { drag = false; if (!engine) { now.at = +e.target.value; put(now.e.v, {p: now.at, ts: Date.now()}); paint(now.at, +e.target.max); } else seek(+e.target.value); };
$('fin').onclick = () => mark(now.e.v);
$('goto').onclick = $('list').onclick = () => {
  const p = now.p; sheet(false); const show = () => document.querySelector('.ep.now')?.scrollIntoView({block: 'center'});
  if (route() === p) show(); else { location.hash = '#p-' + encodeURIComponent(p.id); setTimeout(show, 80); }
};

/* ---------- the full player: slides up, closes with a drag down ---------- */
function sheet(on) {
  if (on && !now) return; document.body.classList.toggle('open', on); $('sheet').inert = !on; for (const id of ['app', 'mini', 'tabs']) $(id).inert = on;
  $('sheet').style.removeProperty('--dy'); place(); (on ? $('down') : $('mopen')).focus({preventScroll: true});
}
function place(dy = 0) { // YouTube must stay one element: moving it in the page would restart the video, so it only changes position
  const s = $('screen'), room = $('stage').querySelector('.room');
  if (!document.body.classList.contains('open') || !room) { s.removeAttribute('style'); return; }
  let y = 0, x = 0, el = room; while (el && el !== $('sheet')) { y += el.offsetTop; x += el.offsetLeft; el = el.offsetParent; }
  s.style.cssText = `width:${room.offsetWidth}px;height:${room.offsetHeight}px;left:${x}px;right:auto;bottom:auto;top:${y + dy - $('sheet').scrollTop}px`;
}
$('mopen').onclick = () => sheet(true); $('down').onclick = () => sheet(false);
addEventListener('keydown', e => { if (e.key === 'Escape' && !document.querySelector('dialog[open]')) sheet(false); });
addEventListener('resize', () => place()); $('sheet').addEventListener('scroll', () => place());
for (const el of [$('grab'), $('stage')]) {
  let y0 = null, dy = 0, t0 = 0;
  el.addEventListener('pointerdown', e => { if (e.button) return; y0 = e.clientY; dy = 0; t0 = Date.now(); });
  addEventListener('pointermove', e => {
    if (y0 === null) return; dy = Math.max(0, e.clientY - y0); if (dy < 6) return;
    document.body.classList.add('drag'); $('sheet').style.setProperty('--dy', dy + 'px'); place(dy);
  });
  const up = e => {
    if (y0 === null) return; y0 = null; document.body.classList.remove('drag');
    if (dy > 130 || dy > 40 && dy / (Date.now() - t0) > .6) return sheet(false);
    $('sheet').style.removeProperty('--dy'); place(); if (dy < 6 && el === $('stage') && e.type === 'pointerup' && engine !== YTE) toggle();
  };
  addEventListener('pointerup', up); addEventListener('pointercancel', up);
}

/* ---------- speed ---------- */
const RATES = [.75, 1, 1.15, 1.25, 1.5, 1.75, 2];
const showRate = () => { $('speed').textContent = 'السرعة ' + (set.rate || 1) + '×'; $('speed').classList.toggle('on', (set.rate || 1) !== 1); $('rates').innerHTML = RATES.map(r => `<button data-r="${r}" class="${r === (set.rate || 1) ? 'on' : ''} ${r === 2 ? 'w' : ''}"><b dir="ltr">${r}×</b></button>`).join(''); };
$('speed').onclick = () => $('spd').showModal();
$('spd').onclick = e => { const r = +e.target.closest('button')?.dataset.r; if (r) { set.rate = r; store(SET, set); engine?.rate(r); showRate(); $('spd').close(); } else if (e.target === $('spd')) $('spd').close(); };

/* ---------- moving progress between devices ---------- */
$('bak').onclick = e => { if (e.target === $('bak')) $('bak').close(); };
$('bcopy').onclick = async () => { const c = $('code'); c.value = JSON.stringify({kamali: 1, prog, last: set.last || ''}); c.select(); try { await navigator.clipboard.writeText(c.value); $('bmsg').textContent = 'نُسخ الرمز.'; } catch { $('bmsg').textContent = 'حدّد الرمز وانسخه.'; } };
$('bput').onclick = () => {
  try {
    const o = JSON.parse($('code').value); if (!o.kamali || typeof o.prog !== 'object') throw 0; let n = 0; const num = x => Math.max(0, Math.floor(+x || 0));
    for (const v in o.prog) if (byV.has(v) && num(o.prog[v].ts) > (prog[v]?.ts || 0)) { const s = o.prog[v]; prog[v] = {p: num(s.p), d: num(s.d) || byV.get(v).e.d, ts: num(s.ts), done: s.done ? 1 : 0}; n++; }
    store(KEY, prog); if (!now && byV.has(o.last)) { set.last = o.last; store(SET, set); reopen(); } render(); $('bmsg').textContent = n ? `تم. حُدّثت ${count(n)}.` : 'ما لديك هنا أحدث، فلم يتغيّر شيء.';
  } catch { $('bmsg').textContent = 'هذا الرمز غير صالح. انسخه كاملًا من الجهاز الآخر.'; }
};

/* ---------- sleep timer ---------- */
const MOON = '<svg viewBox="0 0 24 24"><path d="M20 14.500A8.500 8.500 0 0 1 9.500 4 8.500 8.500 0 1 0 20 14.500z"/></svg>';
$('sleep').innerHTML = MOON + 'النوم';
$('sleep').onclick = () => { $('notimer').hidden = !timer; $('dlg').showModal(); };
$('dlg').onclick = e => { const m = e.target.closest('button')?.dataset.m; if (m) { setTimer(m === 'end' ? 'end' : +m ? Date.now() + m * 60000 : 0); $('dlg').close(); } else if (e.target === $('dlg')) $('dlg').close(); };
function setTimer(t) { timer = t; tint(); engine?.vol(1); $('sleep').classList.toggle('on', !!t); if (!t) $('sleep').innerHTML = MOON + 'النوم'; tickTimer(); }
function tickTimer() {
  if (timer === 'end') { $('sleep').innerHTML = MOON + 'النهاية'; return; } if (!timer) return;
  const left = timer - Date.now();
  if (left <= 0) { save(); engine?.pause(); setTimer(0); return; }
  $('sleep').innerHTML = MOON + (left > 60000 ? Math.ceil(left / 60000) + ' د' : Math.ceil(left / 1000) + ' ث');
  if (left < 15000) engine?.vol(Math.max(.05, left / 15000)); // fade out (an iPhone ignores page volume and just stops)
}

/* ---------- lock screen ---------- */
function media() {
  if (!('mediaSession' in navigator)) return; const M = navigator.mediaSession;
  M.metadata = new MediaMetadata({title: now.e.t, artist: `${byOf(now.p).call || 'الشيخ'} ${byOf(now.p).name}`, album: now.p.title, artwork: [{src: new URL(`covers/${now.p.id}.png`, location.href).href, sizes: '512x512', type: 'image/png'}]});
  const by = s => seek((now.armed ? engine.time() : now.at) + s), h = {play: () => playing || toggle(), pause: () => playing && toggle(), seekbackward: d => by(-(d.seekOffset || 15)), seekforward: d => by(d.seekOffset || 15), seekto: d => seek(d.seekTime), previoustrack: () => $('prev').click(), nexttrack: () => $('next').click()};
  for (const k in h) try { M.setActionHandler(k, h[k]); } catch {}
}
function position(s) { try { navigator.mediaSession.setPositionState({duration: s.d, position: Math.min(s.t, s.d), playbackRate: set.rate || 1}); } catch {} }

setPlaying(false); showRate();
function reopen() { // the last episode, paused at its place
  if (!byV.has(set.last)) return; const x = byV.get(set.last); now = {...x, armed: false, at: resumeAt(x.e)}; face();
}
reopen(); render(); if (route()?.eps.some(e => !e.a)) ytLoad().catch(() => {});
setTimeout(() => lookForAudio().catch(() => {}), 4000);
navigator.storage?.persist?.().catch(() => {});
if ('serviceWorker' in navigator && isSecureContext) navigator.serviceWorker.register('sw.js').catch(() => {});
