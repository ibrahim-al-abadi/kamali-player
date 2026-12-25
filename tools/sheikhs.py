#!/usr/bin/env python3
"""Builds ../nabulsi.js, ../ayman.js and ../shaarawi.js from sheikhs_programmes.py.  python3 tools/sheikhs.py CACHE [--fetch] [--show]
Connected series only, no clips and no loose sermons (the owner's wish), as mp3 from archive.org; YouTube only where a series has no mp3 anywhere.
CACHE/ia/<item>.json: the mp3 files of the items in sheikhs.items. CACHE/ar.json: the playlists in YT with their Arabic titles.
An episode without `a` plays the archive.org file its key `v` names (app.js fills it in). Saved progress hangs on `v`: never change how it is made."""
import collections, json, os, re, subprocess, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
C = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); LIST = HERE + '/sheikhs.items'
YT = {'awlad': 'PLV68oZLEBxKBg90FXwgWTAF1sUZ_ce9Jj', 'aqida': 'PLV68oZLEBxKCd88xXJPjSVimu5XqCw4_s', 'jinn': 'PLV68oZLEBxKDx9oByK-v1A5099MZm7DWS', 'afala': 'PLV68oZLEBxKAahHZGocoMJsHzBFmneuxn',
      'huda': 'PLV68oZLEBxKDN3WODAcsMKFHZ6K5xBl7K', 'subul': 'PLV68oZLEBxKDtNepX1JNthsLDb2kLm3xG', 'sanurihim': 'PLV68oZLEBxKAcVqfJ1Dd6wWllSQ8hweLR', 'akhlaq': 'PLV68oZLEBxKC7aP4P3CNXaDdIxQy4MhY8', 'madarij': 'PLV68oZLEBxKD9cdTssk8YCarm213ZduFa',
      'lugha': 'PL9saDKf7tQ7tfeKVyG4brVYVZQoenUUo_', 'ashara': 'PLZh0jGtk03Rc11BeQYKt4JrvjIlo0MZnx', 'kayfa': 'PLZh0jGtk03RfllaLeQT1bQ07u1cL1OTSi'}
if '--fetch' in sys.argv:
    os.makedirs(C + '/ia', exist_ok=True)
    def item(i):
        d = json.load(urllib.request.urlopen('https://archive.org/metadata/' + urllib.parse.quote(i), timeout=60))
        json.dump({'title': d['metadata'].get('title'), 'files': [f for f in d['files'] if f['name'].lower().endswith('.mp3')]}, open(f'{C}/ia/{i}.json', 'w'), ensure_ascii=False)
    def tube(i): return i, json.loads(subprocess.run(['yt-dlp', '--flat-playlist', '-J', '--extractor-args', 'youtube:lang=ar', 'https://www.youtube.com/playlist?list=' + i], capture_output=True, text=True, check=True).stdout)
    with ThreadPoolExecutor(8) as p: list(p.map(item, open(LIST).read().split())); json.dump(dict(p.map(tube, YT.values())), open(C + '/ar.json', 'w'), ensure_ascii=False)
AR = json.load(open(C + '/ar.json'))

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
nat = lambda s: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', s.lower())]
IA = {}
def files(i, pat=None, least=60):
    """an item's episodes in natural order; where the upload is very large, archive.org's own small copy stands in for it"""
    if i not in IA: IA[i] = json.load(open(f'{C}/ia/{i}.json'))['files']
    small = {re.sub(r'_(64kb|vbr)\.mp3$', '', f['name']): f for f in IA[i] if re.search(r'_(64kb|vbr)\.mp3$', f['name'])}
    r = [f for f in IA[i] if not re.search(r'_(64kb|vbr|128kb)\.mp3$', f['name'], re.I) and sec(f.get('length')) >= least and (not pat or re.search(pat, f['name']))]
    r = [small.get(re.sub(r'\.mp3$', '', f['name'], flags=re.I), f) if int(f['size']) * 8 / 1000 / sec(f['length']) > 160 else f for f in r]
    return sorted(r, key=lambda f: nat(f['name']))
base = lambda f: n(re.sub(r'\.mp3$', '', f['name'].split('/')[-1], flags=re.I))
tag = lambda f: n(f.get('title'))
SHEIKH = r'(ل?فضيلة )?(ا?ل?لدكتور|الدكتور|للدنتور|اادنتور|لدكتور|د\.|م\.|المهندس|للشيخ|الشيخ|لشيخ|الاستاذ|أ\.)? ?(محمد)? ?(راتب)? ?(النابلس?ي?|راتب|رات)$'
FIX = {'الاكرم': 'الأكرم', 'الاعلى': 'الأعلى', 'الاله': 'الإله', 'الاحد': 'الأحد', 'الاول': 'الأول', 'الاخر': 'الآخر', 'الاخلاق': 'الأخلاق', 'اطلاق': 'إطلاق', 'الانانية': 'الأنانية', 'الاثم': 'الإثم', 'اكل': 'أكل', 'الانابة': 'الإنابة', 'الايثار': 'الإيثار', 'الامل': 'الأمل', 'الاخلاص': 'الإخلاص', 'الايمان': 'الإيمان', 'والايمان': 'والإيمان', 'الانسان': 'الإنسان', 'الانبياء': 'الأنبياء', 'بالانبياء': 'بالأنبياء', 'اهمية': 'أهمية', 'انما': 'إنما', 'الاضاءة': 'الإضاءة', 'القران': 'القرآن', 'القرأن': 'القرآن', 'القرءان': 'القرآن', 'الاعجاز': 'الإعجاز', 'للاعجاز': 'للإعجاز', 'الاعمال': 'الأعمال', 'الادلة': 'الأدلة', 'الامكان': 'الإمكان', 'الاتقان': 'الإتقان', 'واشكال': 'وأشكال', 'انزل': 'أنزل', 'ايات': 'آيات', 'اية': 'آية', 'الهويه': 'الهوية', 'الاستبدا': 'والاستبداد', 'والاستبدا': 'والاستبداد', 'إستكمال': 'استكمال', 'الى': 'إلى', 'والاوروبية': 'والأوروبية', 'للإستعمار': 'للاستعمار', 'التحضر1': 'التحضر 1', 'والتحضر1': 'والتحضر 1', 'والتحضر2': 'والتحضر 2', 'فى': 'في', 'النبى': 'النبي', 'الاشراق': 'الإشراق', 'والاشراق': 'والإشراق', 'الاخذ': 'الأخذ', 'بالاسباب': 'بالأسباب', 'انواع': 'أنواع', 'اثمن': 'أثمن', 'الإتصال': 'الاتصال', 'الاناث': 'الإناث', 'الأباء': 'الآباء', 'الجاهليه': 'الجاهلية', 'اسرائيل': 'إسرائيل', 'السامرئى': 'السامري', 'خليف': 'خليفة', 'إسمع': 'اسمع', 'لاأحد': 'لا أحد', 'الالهة': 'الآلهة', 'الأيات': 'الآيات', 'هى': 'هي', 'حرمه': 'حرمة', 'الارض': 'الأرض', 'ادم': 'آدم', 'اداب': 'آداب', 'أداب': 'آداب', 'الاسلام': 'الإسلام', 'والاسلام': 'والإسلام', 'الاحكام': 'الأحكام', 'المقتدرم': 'المقتدر', 'ابراهيم': 'إبراهيم'}  # spelling of the uploaders, whole words
def tidy(t):
    t = n(t); t = re.sub(r'[\u201c\u201d"«»*״]+', ' ', t); t = re.sub(r'\.ّ|ّ', '', t); t = re.sub(r'\( *\)', '', t)
    t = re.sub(r' (للدكتور|رائعة جدا)$', '', t.replace('بنى اسرائيل', 'بني إسرائيل')); t = re.sub(r'[\u0621-\u064a]+\d?', lambda m: FIX.get(m[0], m[0]), t); t = re.sub(r'\( *(\d+) *[\\/]+ *\d+ *\)', r' \1', t); t = re.sub(r' +([،؟!:)])', r'\1', t.replace(' ,', '،')); t = re.sub(r'\( +', '(', t)
    return re.sub(r'\s+', ' ', t).strip(' -–:|.،\\/ـ')
def ar(i, f, t, s=None): return {'v': f"ia:{i}/{f['name']}", 't': t, 'd': sec(f['length']), **({'s': s} if s else {})}
def arch(i, title=None, pat=None, sect=None, order=None, least=60):
    fs = files(i, pat, least); fs = sorted(fs, key=order) if order else fs
    out = []
    for k, f in enumerate(fs, 1):
        t = tidy(title(f, k) if title else tag(f) or base(f)); out.append(ar(i, f, t if len(t) > 1 else f'الدرس {k}', sect(f) if sect else None))
    return out
def tube(key, title, order=None):
    L = [e for e in AR[YT[key]]['entries'] if e.get('duration')]; L = sorted(L, key=lambda e: order(n(e['title']))) if order else L
    return [{'v': e['id'], 't': tidy(title(n(e['title']))), 'd': round(e['duration'])} for e in L]
exact = lambda f: float(f['length']) if re.fullmatch(r'[\d.]+', str(f['length'])) else sec(f['length'])
def lend(eps, key, title):
    """names for files that have only a code, from the same lessons on YouTube. The two copies agree to the second (checked: the lessons
    of `aqida` pair up in order, 1 to 30), so a name is taken only when one lesson and one file have that length and no other"""
    near = lambda d, e: -.6 <= d - e['x'] <= 1.4; L = [(e['duration'], tidy(title(n(e['title'])))) for e in AR[YT[key]]['entries'] if e.get('duration')]; got = 0
    for e in eps: i, f = e['v'][3:].split('/', 1); e['x'] = exact(next(x for x in IA[i] if x['name'] == f))
    for e in eps:
        c = [t for d, t in L if near(d, e)]; back = [x for x in eps if any(near(d, x) for d, t in L if t in c)]
        if len(c) == 1 and len(back) == 1 and not c[0].startswith('رائعة'): e['t'] = f"{e['t']}: {c.pop()}" if re.fullmatch(r'الدرس \d+', e['t']) else c.pop(); got += 1
    print('   named by length', key, got, 'of', len(eps)); [e.pop('x') for e in eps]; return eps
SURA = ('الفاتحة البقرة آل_عمران النساء المائدة الأنعام الأعراف الأنفال التوبة يونس هود يوسف الرعد إبراهيم الحجر النحل الإسراء الكهف مريم طه الأنبياء الحج المؤمنون النور الفرقان الشعراء النمل القصص العنكبوت الروم لقمان السجدة الأحزاب سبأ فاطر يس الصافات ص الزمر غافر فصلت الشورى الزخرف الدخان الجاثية الأحقاف محمد الفتح الحجرات ق الذاريات الطور النجم القمر الرحمن الواقعة الحديد المجادلة الحشر الممتحنة الصف الجمعة المنافقون التغابن الطلاق التحريم الملك القلم الحاقة المعارج نوح الجن المزمل المدثر القيامة الإنسان المرسلات النبأ النازعات عبس التكوير الانفطار المطففين الانشقاق البروج الطارق الأعلى الغاشية الفجر البلد الشمس الليل الضحى الشرح التين العلق القدر البينة الزلزلة العاديات القارعة التكاثر العصر الهمزة الفيل قريش الماعون الكوثر الكافرون النصر المسد الإخلاص الفلق الناس').split()
SURA = [s.replace('_', ' ') for s in SURA]; assert len(SURA) == 114
OUT = collections.OrderedDict()
def prog(by, pre, id, cat, title, desc, eps, about=None):
    assert eps, id; OUT.setdefault(by, []).append({'id': f'{pre}-{id}', 'by': by, 'cat': cat, 'title': title, 'desc': desc, **({'about': about} if about else {}), 'eps': eps})
exec(open(HERE + '/sheikhs_programmes.py').read())

ids = [e['v'] for P in OUT.values() for p in P for e in p['eps']]; dup = [k for k, c in collections.Counter(ids).items() if c > 1]; assert not dup, dup[:5]
assert all(e['t'] and e['d'] for P in OUT.values() for p in P for e in p['eps'])
open(LIST, 'w').write('\n'.join(sorted(IA)) + '\n')
for by, P in OUT.items():
    with open(f'{HERE}/../{by}.js', 'w') as f: f.write('// Generated by tools/sheikhs.py\nPROGRAMS.push(\n' + ',\n'.join(json.dumps(p, ensure_ascii=False, separators=(',', ':')) for p in P) + '\n);\n')
    print('#', by, len(P), 'programmes', sum(len(p['eps']) for p in P), 'episodes', sum(e['d'] for p in P for e in p['eps']) // 3600, 'h, on YouTube', sum(not e['v'].startswith('ia:') for p in P for e in p['eps']), '|', os.path.getsize(f'{HERE}/../{by}.js') // 1024, 'KB')
    if '--show' in sys.argv:
        for p in P: print(p['id'], '|', p['title'], '|', len(p['eps']), '|', sum(e['d'] for e in p['eps']) // 3600, 'h |', ' ; '.join(f"{i}.{e.get('s', '') and '[' + e['s'] + '] '}{e['t']}={e['d']//60}" for i, e in enumerate(p['eps'], 1)))
