#!/usr/bin/env python3
"""Builds ../maghamsi.js: Sheikh Saleh Al-Maghamsi's series.  python3 tools/maghamsi.py CACHE [--fetch] [--show]
Whole episodes only, no clips (the owner's wish). Order of preference for the sound of an episode: mp3 on archive.org (plays behind a
locked screen), else the YouTube video, else an archive.org mp4 (an iPhone stops both when it locks, so both are marked as video).
CACHE/pl/<list id>.json are flat playlists from yt-dlp, CACHE/ia/<item>.json the mp3/mp4 files of archive.org items (maghamsi.items lists them).
Episode key `v` (YouTube id, or "ia:item/file") is what saved progress hangs on: never change how it is made."""
import collections, json, os, re, subprocess, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
C = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); LIST = HERE + '/maghamsi.items'
CH = 'https://www.youtube.com/@alrasekhoon/'
LISTS = {  # full-episode playlists of the channel
 'faraid': 'PLUh1Rr7X1uT65v2qWkGtY1OvMxgRBj3Yr', 'salam6': 'PLUh1Rr7X1uT7QUnPeFqshIJKOXqkxag2r', 'mashariq': 'PLUh1Rr7X1uT7ZaESP2Jfsn4Lm0kdhUgDX', 'salam5': 'PLUh1Rr7X1uT4ZN9UHgAGHbEq42vziR9LG',
 'balad': 'PLUh1Rr7X1uT4MqZMUO4r3jp3Cq0bRBpp5', 'hajj': 'PLUh1Rr7X1uT6-DVfnABpY2tAoqbQlovkS', 'zad': 'PLUh1Rr7X1uT6A0uL2CUCty2QyTt3cSIPC', 'namariq2': 'PLUh1Rr7X1uT6RrJOZq_XhJ-uAR1uKWkvW',
 'kalima': 'PLUh1Rr7X1uT6yHWVqJo-DBY1XrPBsHPq-', 'salam4': 'PLUh1Rr7X1uT7CVoUQYTx9LZSFe3BU1e8_', 'thamarat': 'PLUh1Rr7X1uT7MWocJWWClhZ-WFRyLBJED', 'khatam': 'PLUh1Rr7X1uT5St4D2fjxoeZa16ACH5MVn',
 'namariq': 'PLUh1Rr7X1uT6l18pvTdRMCigZENZjCTIY', 'fiqh': 'PLUh1Rr7X1uT4xxyQPcBmeoWgwmx2OU-65', 'salam2': 'PLUh1Rr7X1uT4jP7XzmdWG-EOf6ZjVADln', 'arjun': 'PLUh1Rr7X1uT5ZNXhSlC2eRBr9kWGPtDDW',
 'salam1': 'PLUh1Rr7X1uT6pTY3ZgMBpSzy3fwAS7mWh', 'baqiyat': 'PLUh1Rr7X1uT7vwPvzP_Y0cBPqgk8jNwKl', 'fasl': 'PLDD2F0635F227B144', 'taammulat': 'PLA6D9137488D3C52E', 'nadra': 'PL1FC1EAE0EC83EB4C',
 'muassal': 'PL5C4B3F4205BD5FE2', 'ruh': 'PL7CFAAC67D9D0AD02', 'asrar': 'PL144779A5DE490595', 'baqi': 'PL26D2750AB4176DED', 'alam': 'PLDE1F919791973C6F', 'madaih': 'PLEEE34326F2931044',
 'lataif': 'PLEC615CD41BB3837D', 'sadiq': 'PLF2289C10FD155361', 'mahasin': 'PL6115CB64104DF409', 'maqam': 'PLAFE5323C0C1A2D04', 'nayirat': 'PLF2884EBE3A665846', 'dhikra': 'PLB26DB073103E852D',
 'qutuf': 'PLE526EE2C9C44267A', 'uqba': 'PL46465E18E1067C4D', 'nur': 'PL6BEB9EAF36F0B783', 'anbiya': 'PLEEE6D2AD071E30F4', 'durr': 'PL8241617782E2DFBA', 'dhawata': 'PL1822922C11DCF677',
 'huwa': 'PL6E79F9137DB2EDD2', 'khazain': 'PL7A93E2FD7BEB13D7', 'saihun': 'PL637903C910BE68F0'}
if '--fetch' in sys.argv:
    for d in ('pl', 'ia'): os.makedirs(f'{C}/{d}', exist_ok=True)
    def tube(i, out): subprocess.run(['yt-dlp', '--flat-playlist', '-J', i], stdout=open(out, 'w'), check=True)
    def item(i):
        d = json.load(urllib.request.urlopen('https://archive.org/metadata/' + urllib.parse.quote(i), timeout=60))
        json.dump({'title': d['metadata'].get('title'), 'files': [f for f in d['files'] if f['name'].lower().endswith(('.mp3', '.mp4'))]}, open(f'{C}/ia/{i}.json', 'w'), ensure_ascii=False)
    with ThreadPoolExecutor(8) as p:
        list(p.map(lambda i: tube('https://www.youtube.com/playlist?list=' + i, f'{C}/pl/{i}.json'), LISTS.values())); list(p.map(item, open(LIST).read().split()))
    tube(CH + 'videos', C + '/videos.json')

def n(t):
    t = str(t or '')
    if re.search('[À-ÿ]{3}', t):  # Arabic tags read as Latin
        try: t = t.encode('latin1').decode('cp1256')
        except UnicodeError: pass
    t = re.sub(r'[\u064b-\u0652\u0670\u0640\u200b-\u200f\u202a-\u202e\u2066-\u2069]', '', t.replace('_', ' '))
    return re.sub(r'\s+', ' ', t.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789'))).strip()
def sec(l):
    try: return round(sum(float(a) * 60 ** i for i, a in enumerate(reversed(str(l or 0).split(':')))))
    except ValueError: return 0
plain = lambda s: re.sub('ؤ', 'و', re.sub('ئ', 'ي', re.sub('ى', 'ي', re.sub('ة', 'ه', re.sub('[أإآٱ]', 'ا', n(s))))))
ONES = 'الاولي الثانيه الثالثه الرابعه الخامسه السادسه السابعه الثامنه التاسعه العاشره'.split(); MASC = 'الاول الثاني الثالث الرابع الخامس السادس السابع الثامن التاسع العاشر'.split()
def num(t, k=None):
    """the episode number, after the programme's own name has been taken out"""
    t = plain(t); t = re.sub(r'14[34]\d ?ه?', ' ', t)
    if k: t = re.sub(k, ' ', t)
    m = re.search(r'(الحادي|الحاديه|الواحده|الثاني|الثانيه|الثالث|الثالثه|الرابع|الرابعه|الخامس|الخامسه|ا?السادس|السادسه|السابع|السابعه|الثامن|الثامنه|التاسع|التاسعه)( عشره?| ?و ?العشرون)', t)
    if m:
        w = m[1].replace('اال', 'ال'); o = 1 if w in ('الحادي', 'الحاديه', 'الواحده') else (ONES.index(w) if w in ONES else MASC.index(w)) + 1
        return o + (10 if 'عشر' in m[2] and 'ون' not in m[2] else 20)
    m = re.search(r'الحلقه? ?(ال\w+)', t)
    if m and m[1] in ONES: return ONES.index(m[1]) + 1
    if m and m[1] == 'العشرون': return 20
    if m and m[1] == 'الثلاثون': return 30
    m = re.search(r'(?:الحلق[هة]|حلق[هة]|الدرس) ?[-(\[{ ]*(\d+)', t) or re.search(r'[(\[{*] ?(\d+) ?[)\]}*]', t) or re.search(r'(?<!\d)(\d{1,3})(?!\d)', t)
    return int(m[1]) if m else None
STOP = {plain(w) for w in 'الشيخ للشيخ لفضيلة صالح المغامسي المغامسى عواد بن برنامج سلسلة سلسله من الحلقة حلقة الحلقه حلقه بعنوان في عن على مع سورة تفسير آيات ايات ج'.split()}
toks = lambda t, k=None: {w for w in re.findall(r'[\u0621-\u064a]+', re.sub(k, ' ', plain(t)) if k else plain(t)) if w not in STOP and len(w) > 1}

IA = {}
def files(i, ext='.mp3'):
    if i not in IA: IA[i] = json.load(open(f'{C}/ia/{i}.json'))
    r = [f for f in IA[i]['files'] if f['name'].lower().endswith(ext) and sec(f.get('length')) > 30]
    return sorted(r, key=lambda f: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', f['name'])])
label = lambda f: n(f['title']) if f.get('title') and re.search('[\u0621-\u064aÀ-ÿ]{3}', str(f['title'])) else n(re.sub(r'\.\w+$', '', f['name'].split('/')[-1]))
loose = lambda k: k and re.sub('[اهيو]', lambda m: {'ا': '[اأإآ]', 'ه': '[هة]', 'ي': '[يىئ]', 'و': '[وؤ]'}[m[0]], k)
FIX = {'البقره': 'البقرة', 'الصدقه': 'الصدقة', 'القران': 'القرآن', 'والقران': 'والقرآن', 'قرانية': 'قرآنية', 'قرانيه': 'قرآنية', 'الانبياء': 'الأنبياء', 'الاعراف': 'الأعراف', 'الاحزاب': 'الأحزاب', 'الاسراء': 'الإسراء', 'الانفال': 'الأنفال', 'الانعام': 'الأنعام', 'اية': 'آية', 'ايات': 'آيات', 'الاية': 'الآية', 'الايات': 'الآيات', 'والايات': 'والآيات', 'ادم': 'آدم', 'الخمسه': 'الخمسة', 'العمريه': 'العمرية', 'الانصار': 'الأنصار', 'الارث': 'الإرث', 'الامر': 'الأمر', 'الام': 'الأم', 'الايام': 'الأيام', 'االجنة': 'الجنة', 'ابراهيم': 'إبراهيم', 'اصحاب': 'أصحاب', 'الانس': 'الإنس', 'الاول': 'الأول', 'الاسراف': 'الإسراف', 'والاقتار': 'والإقتار', 'الانثى': 'الأنثى', 'والانثى': 'والأنثى', 'والقبظ': 'والقبض', 'الهدايه': 'الهداية', 'البشاره': 'البشارة', 'القديروالمقتدر': 'القدير والمقتدر', 'الارائك': 'الأرائك', 'سلاالجزور': 'سلا الجزور', 'اعمام': 'أعمام', 'اثبت': 'أثبت', 'احد': 'أحد', 'المباهله': 'المباهلة', 'حارثه': 'حارثة', 'الاولون': 'الأولون', 'بالدعوه': 'بالدعوة', 'الحديبيه': 'الحديبية', 'مؤته': 'مؤتة', 'مكه': 'مكة', 'ازواج': 'أزواج', 'اولاد': 'أولاد', 'ام': 'أم', 'الحبشيه': 'الحبشية', 'زمعه': 'زمعة', 'ابو': 'أبو', 'اعلام': 'أعلام', 'السيره': 'السيرة', 'الحكمه': 'الحكمة', 'النصيحه': 'النصيحة', 'قيمه': 'قيمة', 'الامثال': 'الأمثال', 'النبويه': 'النبوية', 'الاقصى': 'الأقصى', 'الايضاح': 'الإيضاح', 'خله': 'خلة', 'الإعتذار': 'الاعتذار', 'الإثنين': 'الاثنين', 'إسمه': 'اسمه', 'صفتة': 'صفته', 'الخاتمه': 'الخاتمة', 'أسمائه': 'أسماؤه', 'ألهية': 'إلهية', 'آلهية': 'إلهية', 'الايمان': 'الإيمان', 'الاسود': 'الأسود', 'والعباده': 'والعبادة', 'نبويه': 'نبوية', 'اسماعيل': 'إسماعيل', 'خاصه': 'خاصة', 'ازر': 'آزر', 'تكماة': 'تكملة', 'انزل': 'أنزل', 'الإ': 'إلا', 'سورتي': 'سورتا', 'اصول': 'أصول', 'ارض': 'أرض', 'اسباغ': 'إسباغ', 'اخبرني': 'أخبرني', 'سليمان1': 'سليمان 1', 'سليمان2': 'سليمان 2', 'الدين2': 'الدين 2', 'إحداد': 'الإحداد', 'ياجوج': 'يأجوج', 'وماجوج': 'ومأجوج', 'عزوجل': 'عز وجل', 'ومعاني': 'ومعانٍ', 'لاإله': 'لا إله', 'نبيناﷺ': 'نبينا ﷺ', 'محمدﷺ': 'محمد ﷺ', 'تاملات': 'تأملات', 'الى': 'إلى'}  # spelling of titles as typed by the uploaders, whole words
def tidy(t, k=None):
    """the episode's own title: what is left without the programme, the number and the sheikh"""
    t = n(t); t = re.sub(r'(\.(flv|avi|mp3|mp4))+$', '', t); t = re.sub(r'^\d{1,4} ?-+ ?', '', t); t = re.sub('الشيخصالح', 'الشيخ صالح', t)
    m = re.search(r'بعن?وان\s*(.*)', t)
    if m and len(m[1]) > 2: t = m[1]
    t = re.sub(r'(:?ــ?|[-–|/:])?\s*(لفضيلة |مع )?(الشيخ|للشيخ)\s*(صالح)?\s*(بن عواد)?\s*(المغامس[يى]?)?', ' ', t); t = re.sub(r'(صالح )?(بن عواد )?المغامس[يى]', ' ', t)
    if k: t = re.sub(r'((من|في) (برنامج|سلسلة)? ?)?' + loose(k), ' ', t)
    t = re.sub(r'(من |في )?(برنامج|سلسلة|سلسله)(?=\s|$)', ' ', t); t = re.sub(r'ا?الحلق[ةه]?\s*[-(\[{]*\s*(\d+|ال[أا]ولى|(الحادية|الحادي|الواحدة|الثانية|الثاني|الثالثة|الثالث|الرابعة|الرابع|الخامسة|الخامس|ا?السادسة|ا?السادس|السابعة|السابع|الثامنة|الثامن|التاسعة|التاسع)( عشرة?| ?و ?العشرون)?|العاشرة?|العشرون|الثلاثون)\s*[)\]}]*( وال[أا]خير[ةه])?', ' ', t)
    t = re.sub(r'(?<!\w)حلق[ةه]\s*[(]?\s*\d+[)]?( وال[أا]خير[ةه])?', ' ', t); t = re.sub(r'^\W*[(\[{*]?\s*\d{1,3}\s*[)\]}*]', ' ', t); t = re.sub(r'\(\s*(\d{1,3})\s*\)', r' \1 ', t); t = re.sub(r'(- )?(رمضان )?14[34]\d ?ه', ' ', t); t = re.sub(r'(?<=\d)(الى|إلى)', r' \1', t); t = re.sub(r'(ال[آأا]ي[ةه])(\d)', r'\1 \2', t)
    t = re.sub(r'[*"«»{}\[\]“”=۩]+', ' ', t); t = re.sub(r'(?<=\D)[-–:_.|،ـ]{2,}', ' ', t); t = re.sub(r'\( *\)', ' ', t); t = re.sub(r'\s+وال[أا]خير[ةه]\s*$', ' ', t); t = t.replace('الجزءال', 'الجزء ال').replace('سورة ال عمران', 'سورة آل عمران').replace('ال إحداد', 'الإحداد').replace(' - -', ' - '); t = re.sub(r'\s+', ' ', t).strip()
    t = re.sub(r'^\((.*)\)$', r'\1', t); t = re.sub(r'^0\d{1,2} ?(?=[\u0621-\u064a])', '', t); t = re.sub(r'(?<=[\u0621-\u064a]) - (\d)$', r' \1', t); t = '' if re.fullmatch(r'\d+', t) else t
    t = re.sub(r'[\u0621-\u064a]+', lambda m: FIX.get(m[0], m[0]), t)
    return t.strip(' -–:_.|،,/()ـ') if t.count('(') != t.count(')') else t.strip(' -–:_.|،,/ـ')

USED = {}
def ep(v, t, d, a=None, no=None, s=None):
    if no: t = re.sub(rf'^0?{no}[ -]*(?=[\u0621-\u064a])', '', t)
    e = {'v': v, 't': re.sub(r'^(.{4,}) \1$', r'\1', t), 'd': d}
    if a:
        assert a not in USED, (a, USED[a], v); USED[a] = v; e['a'] = a
    if no: e['n'] = no
    if s: e['s'] = s
    return e
def ar(i, f, t, no=None, s=None): return ep(f"ia:{i}/{f['name']}", t, sec(f['length']), f"{i}/{f['name']}", no, s)
def arch(i, k=None, keep=lambda f: True, title=None, nums=True, order=None):
    """a programme straight from one archive.org item"""
    out = []
    for j, f in enumerate([f for f in files(i) if keep(f)], 1):
        l = label(f); no = num(l, k) if nums is True else j if nums else None; t = tidy(l, k)
        if title: t = title(t, no or j, f)
        out.append(ar(i, f, t if len(t) > 1 else f'الحلقة {no or j}', no))
    if nums is True: out.sort(key=lambda e: e.get('n') or 999)
    if order: out.sort(key=order)
    return out
def tube(key): return [x for x in json.load(open(f'{C}/pl/{LISTS[key]}.json'))['entries']]
def find(d, t, no, pools, k, ext='.mp3', far=100):
    """the archive.org copy of one episode: in the programme's own items by number (or title) and length, in mixed libraries by title and length"""
    best = None; T = toks(t, k)
    for i, own in pools:
        for f in files(i, ext):
            a = f"{i}/{f['name']}"
            if a in USED: continue
            gap = abs(sec(f['length']) - d); l = label(f)
            if gap > far: continue
            U = toks(l, k); sim = len(T & U) / max(1, min(len(T), len(U))) if T and U else 0; same = no is not None and num(l, k) == no
            here = own or (k and re.search(k, plain(l)))
            ok = here and same and (gap <= 5 or sim >= .5 or not U or not T) or here and sim >= .6 and no is None or here and sim >= .99 and gap <= 60 or not here and gap <= 45 and sim >= .75 and len(T & U) >= min(2, len(T)) and len(T) and abs(len(T) - len(U)) <= 1
            if ok:
                q = (same, sim >= .5 and gap <= 3, own, sim, -gap)
                if best is None or q > best[0]: best = (q, a)
    return best and best[1]
def yt(key, pools=(), k=None, least=0, title=None, nums=True, rev=False, extra=None, mp4=(), sect=None, far=100, sound=None):
    """a programme from the channel's playlist, with the sound from archive.org wherever a copy exists; numbers missing on the channel come from there too"""
    out, seen = [], set(); L = [x for x in tube(key) if (x.get('duration') or 0) > least]
    for x in reversed(L) if rev else L:
        no = num(x['title'], k) if nums else None; t = tidy(x['title'], k)
        if x['id'] in seen or no and any(e.get('n') == no for e in out): continue
        seen.add(x['id']); a = find(x['duration'], x['title'], no, pools, k, far=far) if not sound else sound(x, no)
        if title: t = title(t, no, x)
        out.append(ep(x['id'], t if len(t) > 1 else f'الحلقة {no}', x['duration'], a, no))
    have = {e.get('n') for e in out}
    for ext, src in (('.mp3', pools), ('.mp4', mp4)):
        for i, own in src:
            if not own or not nums: continue
            for f in files(i, ext):
                no = num(label(f), k)
                if no and no not in have and no <= max([x for x in have if x] + [30]) and f"{i}/{f['name']}" not in USED and sec(f['length']) > least:
                    have.add(no); t = tidy(label(f), k); out.append(ar(i, f, t if len(t) > 1 else f'الحلقة {no}', no))
    if nums: out.sort(key=lambda e: e.get('n') or 999)
    if sect:
        for e in out: e['s'] = sect(e)
    return out
def shelf(a, b, i='menhag_scholar_saleh-bin-awad-amqamsi'):
    """a run of neighbours in the big mixed library, whose files end in a serial number: one programme, in order"""
    q = {int(re.search(r'(\d+)\.mp3$', f['name'])[1]): f for f in files(i) if re.search(r'\d\.mp3$', f['name'])}
    return [(i, q[k], tidy(re.sub(r'_?\d+\.mp3$', '', f['name'])) if (f := q[k]) else '') for k in range(a, b + 1) if k in q]
P = []
def prog(id, cat, title, desc, eps, about=None):
    assert eps, id
    if [e.get('n') for e in eps] == list(range(1, len(eps) + 1)): [e.pop('n') for e in eps]
    P.append({'id': 'mg-' + id, 'by': 'maghamsi', 'cat': cat, 'title': title, 'desc': desc, **({'about': about} if about else {}), 'eps': eps})
exec(open(HERE + '/maghamsi_programmes.py').read())

ids = [e['v'] for p in P for e in p['eps']]; dup = [k for k, c in collections.Counter(ids).items() if c > 1]; assert not dup, dup
assert all(e['t'] and e['d'] for p in P for e in p['eps'])
open(LIST, 'w').write('\n'.join(sorted(IA)) + '\n')
with open(HERE + '/../maghamsi.js', 'w') as f:
    f.write('// Generated by tools/maghamsi.py\nPROGRAMS.push(\n' + ',\n'.join(json.dumps(p, ensure_ascii=False, separators=(',', ':')) for p in P) + '\n);\n')
for p in P:
    x = [e.get('n', i + 1) for i, e in enumerate(p['eps'])]; mp3 = sum(e.get('a', '').lower().endswith('.mp3') for e in p['eps'])
    print(p['id'], '|', p['title'], '|', len(x), '| mp3', mp3, '| video', len(x) - mp3, '|', sum(e['d'] for e in p['eps']) // 3600, 'h | gaps', [i for i in range(1, max(x)) if i not in x][:20])
    if '--show' in sys.argv: print('   ', ' ; '.join(f"{e.get('n', i + 1)}.{e['t']}={e['d']//60}{'' if e.get('a', '').endswith('mp3') else '✗'}" for i, e in enumerate(p['eps'])))
print('episodes', len(ids), 'mp3', sum(e.get('a', '').lower().endswith('.mp3') for p in P for e in p['eps']))
