'use strict';
/* The look: every programme is a record with its own label colour, in a plain sleeve that carries its title.
   On the turntable the arm stands where the needle would be: it moves from the rim to the label as the episode advances. */
// The sheikhs, in the order of the switch on the first screen. A programme names its own in `by`; the first is meant when it has none.
const SHEIKHS = [{id: 'kamali', short: 'الكملي', name: 'سعيد الكملي', first: 'sira'}, {id: 'maghamsi', short: 'المغامسي', name: 'صالح المغامسي', first: 'mg-durus'}, {id: 'nabulsi', call: 'الدكتور', short: 'النابلسي', name: 'محمد راتب النابلسي', first: 'nb-tafsir'},
  {id: 'shaarawi', short: 'الشعراوي', name: 'محمد متولي الشعراوي', first: 'sh-khawatir'}, {id: 'ayman', call: 'المهندس', short: 'م. أيمن', name: 'أيمن عبد الرحيم', first: 'ay-wai'}];
const byOf = p => SHEIKHS.find(s => s.id === p.by) || SHEIKHS[0];
const LABELS = [['#d93f24', '#fff'], ['#e3a92b', '#161616'], ['#2450a8', '#fff'], ['#eab2aa', '#161616'], ['#1f6a70', '#fff'], ['#d9c7a0', '#161616'], ['#7c2230', '#fff'], ['#9cc6de', '#161616']];
const styleOf = p => { const [c, i] = LABELS[p.id === 'sira' ? 0 : (PROGRAMS.indexOf(p) * 3 + 2) % 8]; return {c, i}; };
const paintOf = p => { const s = styleOf(p); return `--c:${s.c};--i:${s.i}`; };

const disc = p => `<svg class="disc" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="50" fill="#141414"/><g fill="none" stroke="#303030" stroke-width=".7">${[45, 40.500, 36, 31.500, 27].map(r => `<circle cx="50" cy="50" r="${r}"/>`).join('')}</g><path d="M50 50 22 10A49 49 0 0 1 39 3zM50 50l28 40a49 49 0 0 1-17 7z" fill="#fff" fill-opacity=".1"/><circle cx="50" cy="50" r="20" fill="${styleOf(p).c}"/><circle cx="50" cy="50" r="2.200" fill="#fdfaf0"/></svg>`;
const sleeve = p => `<span class="slv" style="${paintOf(p)}">${disc(p)}<span class="card"><b>${esc(p.title)}</b><i>${esc(byOf(p).name)}</i></span></span>`;

// Turntable units: the record has radius 1 and its centre at 0,0
const PIVOT = [.86, -.98], ARM = 1.45, REST = -6;
const table = (p, no) => `<div class="tt" style="${paintOf(p)}"><div class="rec"><div class="lab"><b>${esc(p.title)}</b><i></i><small class="num">${no ? 'الحلقة ' + no : ''}</small></div></div>
  <svg class="arm" viewBox="-1.080 -1.300 2.260 2.420" aria-hidden="true"><defs><linearGradient id="chrome" x1="0" x2="1"><stop offset="0" stop-color="#8d8d8d"/><stop offset=".35" stop-color="#fff"/><stop offset=".6" stop-color="#c9c9c9"/><stop offset="1" stop-color="#7a7a7a"/></linearGradient></defs>
  <circle cx="${PIVOT[0]}" cy="${PIVOT[1]}" r=".185" fill="#f4f3ee" stroke="#d6d3c8" stroke-width=".012"/>
  <g class="swing" style="--a:${REST}deg"><path d="M0-.24V0" stroke="#4a4a4a" stroke-width=".075" stroke-linecap="round"/><path d="M0 0V.62C0 .92.075.98.05 1.140L.020 1.270" fill="none" stroke="#6f6f6f" stroke-width=".050" stroke-linecap="round"/><path d="M0 0V.62C0 .92.075.98.05 1.140L.020 1.270" fill="none" stroke="#e9e9e9" stroke-width=".030" stroke-linecap="round"/>
    <g transform="translate(.012 1.340) rotate(14)"><rect x="-.062" y="-.130" width=".124" height=".270" rx=".022" fill="#fbfbf9" stroke="#bdbab0" stroke-width=".010"/><path d="M.062.030h.050" stroke="#9a9a9a" stroke-width=".020" stroke-linecap="round"/></g></g>
  <circle cx="${PIVOT[0]}" cy="${PIVOT[1]}" r=".085" fill="url(#chrome)" stroke="#a9a69c" stroke-width=".008"/></svg></div>`;
// f: 0..1 through the episode, or null to park the arm beside the record
function aim(tt, f) {
  if (!tt) return; let a = REST;
  if (f != null) {
    const r = .93 - .5 * Math.min(1, Math.max(0, f)), D = Math.hypot(...PIVOT), toC = Math.atan2(-PIVOT[1], -PIVOT[0]);
    a = (toC - Math.acos((D * D + ARM * ARM - r * r) / (2 * D * ARM))) * 180 / Math.PI - 90;
  }
  if (Math.abs(a - (tt._a ?? 999)) > .03) { tt._a = a; tt.querySelector('.swing').style.setProperty('--a', a.toFixed(2) + 'deg'); }
}
