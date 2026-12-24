#!/usr/bin/env python3
"""Builds ../data.js.  python3 tools/build.py CACHE [--fetch]
--fetch downloads the channel's video list (needs yt-dlp) and the archive.org file lists into CACHE first.
Episode key `v` (YouTube id, or "ia:item/file") is what saved progress hangs on: never change how it is made."""
import json, os, re, subprocess, sys, urllib.request, collections
from concurrent.futures import ThreadPoolExecutor
C = sys.argv[1]; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data.js')
ITEMS = '''char7.elmowata2 sera-saeed-kumaly MatneAlBachar FiRihabRamadan way_212_201605 aadab_alKamli AlJawharAlMaknoune
MohadarateSaidAlKamali SaidAlKamaliKhotab saed-kamli_qrtoba-audio-series-2341 saed-kamli_qrtoba-audio-series-2342
saed-kamli_qrtoba-audio-series-2345 saed-kamli_qrtoba-audio-series-2346 saed-kamli_qrtoba-audio-series-2347
saed-kamli_qrtoba-audio-series-2352 saed-kamli_qrtoba-audio-scholar-65-misc said-alkamaly al-mowataa_Mix al-mowataa_Men saidalkamli 2Low0
saeed-alkamli-videos moharram1000_gmail_20171116_1324 moharram1000_gmail_4_201711 way_520'''.split()
if '--fetch' in sys.argv:
    os.makedirs(C + '/ia', exist_ok=True)
    with open(C + '/videos.json', 'w') as f:
        subprocess.run(['yt-dlp', '--flat-playlist', '-J', 'https://www.youtube.com/@elkamali/videos', '--extractor-args', 'youtube:lang=ar'], stdout=f, check=True)
    def get(i): urllib.request.urlretrieve('https://archive.org/metadata/' + i, f'{C}/ia/{i}.json')
    with ThreadPoolExecutor(6) as p: list(p.map(get, ITEMS))

def n(t):
    t = re.sub(r'[\u064b-\u0652\u0670\u0640\u200b-\u200f\u202a-\u202e\u2066-\u2069]', '', t or '')
    return re.sub(r'\s+', ' ', t.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789'))).strip()
def sec(l):
    l = str(l or 0)
    return round(sum(float(a) * 60 ** i for i, a in enumerate(reversed(l.split(':')))))
NAME = r'(?:الشيخ|للشيخ|لشيخ)[.]? *(الدكتور)? *(سعيد)? *(الكملي|الكولي)( حفظه الله)?'
def clean(t):
    t = re.sub(r'(?<!\S)ـ+|ـ+(?!\S)', ' - ', t or '')  # a lone tatweel is a dash
    t = re.sub(r"#\S+", '', n(t)); t = re.sub(r"'{2,}|\"+|''", '"', t)
    t = re.sub(r'(\s*[\-–|/.,:؛!؟»")❤…]+\s*)' + NAME + r'[\s\-–|/.\d]*$', lambda m: m[1].strip(' -–|/.,:؛'), t)
    t = re.sub(r'\s+(من روائع مقاطع |من روائع |من درر )?(مع |يرويها لنا |يحكيها لنا |لفضيلة )?' + NAME + r'[\s\-–|/.\d]*$', lambda m: m[0] if m[2] == 'مع ' or not re.search(r'للشيخ|لفضيلة|من روائع|من درر|لنا', m[0]) else '', t); t = re.sub(r'^[\s\-ـ–|:.]*(20\d\d)?[\s\-ـ–|:.]*', '', t)
    t = re.sub(r'"\s*([^"]+?)\s*"', r'«\1»', t).replace('"', '')
    t = re.sub(r'\s+([!؟،.:])', r'\1', t); t = re.sub(r'\.{2,}', '… ', t)
    return re.sub(r"\s+", " ", t).strip(" -–|/،").replace("االله", "الله")
V = json.load(open(C + '/videos.json'))['entries']; Y = {x['id']: x for x in V}; T = {x['id']: n(x['title']) for x in V}
IA = {i: [f for f in json.load(open(f'{C}/ia/{i}.json'))['files'] if f['name'].lower().endswith('.mp3')] for i in ITEMS}

# archive.org copies of channel videos: same YouTube id in the file name or same title, and in both cases the same length
key = lambda t: re.sub(r'[\W_]', '', n(t))
# more.json: copies under another title, checked by hand (same talk, same length)
AUD, bt = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'more.json'))), collections.defaultdict(list)
for f in IA['saeed-alkamli-videos']:  # the channel itself as mp3, newest first and still growing: "mp3/0004 <YouTube id> [title].mp3"
    m = re.match(r'mp3/\d+ ([\w-]{11}) \[', f['name'])
    if m and m[1] in Y and abs(Y[m[1]]['duration'] - sec(f.get('length'))) <= 5: AUD[m[1]] = f"saeed-alkamli-videos/{f['name']}"
for i, fs in IA.items():
    for f in fs:
        s, stem = sec(f.get('length')), f['name'][:-4]
        m = re.search(r'([\w-]{11})(_low0)?$', stem)
        if m and m[1] in Y and abs(Y[m[1]]['duration'] - s) < 4: AUD.setdefault(m[1], f"{i}/{f['name']}")
        for t in {stem.split('/')[-1], f.get('title') or ''}: bt[key(t)].append((s, f"{i}/{f['name']}"))
for v in Y:
    if v not in AUD:
        for s, u in bt.get(key(Y[v]['title']), []):
            if abs(s - Y[v]['duration']) < 4: AUD[v] = u; break

used = set()
def yt(v, title=None, num=None, a=None, s=None):
    used.add(v); e = {'v': v, 't': title or clean(Y[v]['title']), 'd': Y[v]['duration']}
    a = a or AUD.get(v)
    if a: e['a'] = a
    if num: e['n'] = num
    if s: e['s'] = s
    return e
def ar(i, f, title, num=None, s=None):
    e = {'v': f"ia:{i}/{f['name']}", 't': title, 'd': sec(f['length']), 'a': f"{i}/{f['name']}"}
    if num: e['n'] = num
    if s: e['s'] = s
    return e
def num(t): m = re.search(r'\d+', t); return int(m[0]) if m else None
def same(v, i, k):  # archive file k of item i, only when it really is this video
    f = sorted(IA[i], key=lambda f: f['name'])[k]
    return f"{i}/{f['name']}" if abs(sec(f['length']) - Y[v]['duration']) < 5 else None
def series(pat, title=lambda t, k: t):
    d = {}
    for v in reversed(list(Y)):
        if v not in used and re.search(pat, T[v]):
            k = num(re.sub(pat, '', T[v], count=1) if '(' not in pat else re.search(pat, T[v])[1])
            if k in d: used.add(v)
            else: d[k] = v
    return [yt(d[k], title(T[d[k]], k), k) for k in sorted(d, key=lambda k: k or 0)]
P = []
def prog(id, cat, title, desc, eps, about=None, topics=()):
    if [e.get('n') for e in eps] == list(range(1, len(eps) + 1)): [e.pop('n') for e in eps]
    P.append({'id': id, 'cat': cat, 'title': title, 'desc': desc, **({'about': about} if about else {}), 'topics': list(topics), 'eps': eps})
FQ, TF, SR, AD, WZ, CL = 'الحديث والفقه', 'التفسير', 'السيرة والتاريخ', 'اللغة والأدب', 'المواعظ والمحاضرات', 'مقاطع قصيرة'

# ---- الموطأ
SEC = [(1, 'كتاب وقوت الصلاة'), (17, 'كتاب الطهارة'), (57, 'كتاب الصلاة'), (84, 'كتاب السهو والجمعة'), (96, 'الصلاة في رمضان وصلاة الليل'), (113, 'كتاب صلاة الجماعة'), (130, 'كتاب قصر الصلاة في السفر'),
       (185, 'العيدان وصلاة الخوف'), (192, 'الكسوف والاستسقاء'), (203, 'كتاب القبلة'), (209, 'كتاب القرآن والدعاء'), (243, 'كتاب الجنائز وأول الزكاة'), (286, 'كتاب الزكاة وأول الصيام'), (336, 'كتاب الصيام'), (369, 'كتاب الاعتكاف')]
sect = lambda k: [s for a, s in SEC if a <= k][-1]
muw = {}
for v in Y:
    t = T[v]
    if 'الجامع' in t or Y[v]['duration'] < 1300 or not re.search(r'مجا?لل?س الموطأ|م\.الموطأ|الدرس 235|درس 243|شرح الموطأ للشيخ سعيد الكملي الدرس', t): continue
    k = 235 if '235' in t else 243 if '243' in t else num(t)
    if not k or (k == 16 and 'عائشة' in t): continue
    if k in muw: used.add(v)
    else: muw[k] = v
c7 = {num(f['name']): f for f in IA['char7.elmowata2']}
MT = {266: 'شرح فائدة نحوية: معاني حرف «إن»', 286: 'إخراج الزكاة قبل وقتها'}
def mt(k, v=None):
    if k in MT: return MT[k]
    if k in c7: t = re.sub(r'\bتممة\b', 'تتمة', n(c7[k]['title'])); t = re.sub(r'(?<=\D) 0(\d)', r' (\1)', t); return t.strip('. ')
    t = re.sub(r'مجا?لل?س الموطأ|درس ماتع من|درس ماتع و|جديد|الدرس|2022|\b%d\b|تتمة باب الزكاة|باب باب' % k, lambda m: {'باب باب': 'باب', 'تتمة باب الزكاة': 'تتمة الزكاة', 'درس ماتع و': ''}.get(m[0], ''), clean(re.sub(r'(?<=\D)%d(?=\D|$)' % k, ' ', T[v])))
    t = re.sub(r'\s+', ' ', t).strip(' -–/.()،|…'); t = re.sub(r'(الشيخ )?سعيد الكملي.*$', '', t).strip(' -–/.()،|…')
    t = re.sub(r'^كتاب \S+ ?- ?(?=باب|فدية)', '', t)
    return t if len(t) > 3 else f'الدرس {k}'
eps = []
for k in range(1, max(muw) + 1):
    v = muw.get(k)
    if v: eps.append(yt(v, mt(k, v), k, f"char7.elmowata2/{c7[k]['name']}" if k in c7 else None, sect(k)))
    elif k in c7: eps.append(ar('char7.elmowata2', c7[k], mt(k), k, sect(k)))
prog('muwatta', FQ, 'شرح موطأ الإمام مالك', 'المشروع الأكبر للشيخ: شرح أحاديث الموطأ بابًا بابًا، من أوقات الصلاة إلى الاعتكاف.', eps,
     'شرح متصل لموطأ الإمام مالك برواية يحيى بن يحيى الليثي. يقف الشيخ عند كل حديث: رجاله، ولغته، وفقهه، وأقوال المذاهب فيه، ويستطرد إلى الشعر والتاريخ. الدروس مرتبة على كتب الموطأ، فاختر الكتاب الذي تريده أو ابدأ من أوله.')
JT = {28: 'باب ما جاء في وباء المدينة', 29: 'باب ما جاء في الطاعون', 30: 'لماذا نُهي عن الفرار من الطاعون؟', 31: 'كتاب الجامع: الدرس 31', 35: 'باب النهي عن القول بالقدر', 16: 'عائشة رضي الله عنها… عقل عظيم وقلب أحبه النبي ﷺ'}
J = {}
for v in Y:
    if ('كتاب الجامع' in T[v] and 'مجالس الموطأ' in T[v]) or 'Muwatta' in T[v] or ('مجالس الموطأ' in T[v] and '16-' in T[v].replace(' ', '') and 'عائشة' in T[v]): J.setdefault(num(T[v]), v)
prog('jami', FQ, 'الموطأ: كتاب الجامع', 'فضل المدينة وسكناها، والوباء والطاعون، والقدر، مع سير عدد من الصحابة.',
     [yt(J[k], JT.get(k) or re.sub(r'^[\s\-]*(شرح مفصل)', r'\1', re.sub(r'^مجالس الموطأ[\s\-]*\d+[\s\-]*كتاب الجامع[\s\-]*', '', clean(Y[J[k]]['title']))), k) for k in sorted(J)],
     'كتاب الجامع هو آخر كتب الموطأ، ويجمع أبوابًا متفرقة. يشرحه الشيخ في سلسلة مستقلة عن الترقيم العام لمجالس الموطأ.', ['الدعاء للمدينة وأهلها وسكناها', 'تحريم المدينة ووباؤها', 'الطاعون وأحكامه', 'النهي عن القول بالقدر'])
def files(i): return sorted(IA[i], key=lambda f: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', f['name'])])
B = {1: 'مقدمة في أهمية طلب علم الفقه', 2: 'باب أقسام المياه وما يرفع الحدث', 3: 'باب الأعيان الطاهرة والنجسة'}
prog('bashar', FQ, 'شرح متن البشار', 'الفقه المالكي من أوله في 26 درسًا مطولًا، على نظم محمد البشار.', [ar('MatneAlBachar', f, B.get(k, f'الدرس {k}'), k) for k, f in enumerate(files('MatneAlBachar'), 1)],
     'شرح منظومة الشيخ محمد البشار «أسهل المسالك» في الفقه المالكي. دروس طويلة متسلسلة تناسب من يريد دراسة الفقه على الترتيب.')
prog('risala-salat', FQ, 'رسالة ابن أبي زيد: الصلاة', 'أوقات الصلاة، والأذان والإقامة، وصفة الصلاة المفروضة والنوافل.', [yt('W1Uy1GFhR8E', 'أوقات الصلاة وأسماؤها، والأذان والإقامة'), yt('i75ITWDmfmY', 'الأذان والإقامة، وصفة العمل في الصلوات المفروضة'), yt('Zmp2ECvHz4A', 'صفة العمل في الصلوات المفروضة والنوافل والسنن (1)'), yt('Eyg39YkGYBE', 'صفة العمل في الصلوات المفروضة والنوافل والسنن (2)')],
     'شرح أبواب الصلاة من «الرسالة» لابن أبي زيد القيرواني، وهي من أشهر متون الفقه المالكي.')
prog('risala-siyam', FQ, 'رسالة ابن أبي زيد: الصيام', 'أحكام الصيام في الفقه المالكي في أربعة مجالس.', [yt(v, f'الجزء {k}') for k, v in enumerate(['hM1Z7b0XgOc', 'PbsrMml0MOU', 'dpWmJEq5774', 'gto_ZtO1V3s'], 1)], 'شرح أبواب الصيام من «الرسالة» لابن أبي زيد القيرواني.'); used.add('se0SUcATfmo')
sub = lambda t: re.sub(r'^[\[(]\d+[\])]\s*', '', n(t))
prog('fiqh-siyam', FQ, 'فقه الصيام', 'ثبوت الشهر، والنية، والمفطرات، والقضاء، في ستة دروس.', [ar('saed-kamli_qrtoba-audio-series-2352', f, sub(f['title'])) for f in files('saed-kamli_qrtoba-audio-series-2352')], 'شرح أبيات الصيام من منظومة في الفقه المالكي، بيتًا بيتًا.')
prog('mundhiri', FQ, 'الأربعون في الأحكام للمنذري', 'وقفات مع أحاديث الأحكام التي جمعها الحافظ المنذري.', [yt(v, 'المجلس ' + o) for v, o in zip(['kw8LFi2gDWM', 'sk4C-WIaenA', 'ERaN6LPyoPg', 'gkK8y-OxE7s'], ['الأول', 'الثاني', 'الثالث', 'الرابع'])])

# ---- التفسير
def tafsir(id, name, pat, desc, item=None, first=None, order=None):
    d = {}
    for v in reversed(list(Y)):
        if re.search(pat, T[v]) and Y[v]['duration'] > 1200:
            k = 1 if 'الأول' in T[v] else num(T[v]); d.setdefault(k, v) if k else None
    if first: d[1] = first
    q = {num(re.search(r'\((\d+)\)', f['title'])[1]): f for f in IA[item]} if item else {}
    out = []
    for k in sorted(set(d) | set(q)):
        t = sub(q[k]['title']) if k in q else f'الجزء {k}'
        t = re.sub(r'[{(]\s*', '«', t); t = re.sub(r'\s*[})]', '»', t)
        near = k in q and k in d and abs(sec(q[k]['length']) - Y[d[k]]['duration']) < 90
        if k in d: out.append(yt(d[k], t if near or k not in q else f'الجزء {k}', k, f"{item}/{q[k]['name']}" if near else None))
        else: out.append(ar(item, q[k], t, k))
    prog(id, TF, name, desc, out)
tafsir('fath', 'تفسير سورة الفتح', r'تفسير سورة الفتح', 'صلح الحديبية وبيعة الرضوان وما وعد الله به المؤمنين.', 'saed-kamli_qrtoba-audio-series-2342')
tafsir('hujurat', 'تفسير سورة الحجرات', r'تفسير سورة الحجرات', 'سورة الآداب: الأدب مع النبي ﷺ، والتثبت من الأخبار، وحقوق الأخوة.')
tafsir('qaf', 'تفسير سورة ق', r"تفسير سورة '' ?ق", 'البعث، وسكرة الموت، ومشاهد يوم القيامة.')
tafsir('rahman', 'تفسير سورة الرحمن', r'تفسير سورة الرحمن', 'نعم الله على الثقلين، ووصف الجنتين.', 'saed-kamli_qrtoba-audio-series-2341', '9Iqqgzbw8V4')
tafsir('insan', 'تفسير سورة الإنسان', r'تفسير سورة الإنسان', 'خلق الإنسان، وجزاء الأبرار ونعيمهم.', 'saed-kamli_qrtoba-audio-series-2345')
S = {num(re.sub(r'من 6', '', T[v])): v for v in Y if re.search(r'تفسير ?سورة السجدة', T[v])}
prog('sajda', TF, 'تفسير سورة السجدة', 'الخلق والبعث وصفات المؤمنين، في ستة مجالس.', [yt(S[k], f'الجزء {k}', k) for k in sorted(S)])
prog('majalis-tafsir', TF, 'مجالس التفسير', 'الدروس من 9 إلى 12، وهي المتاحة من السلسلة على القناة.', series(r'^مجالس التفسير الدرس|^مجالس التفسير.{0,3}الدرس', lambda t, k: f'الدرس {k}'))
aya = [v for v in reversed(list(Y)) if re.search(r'[آا]ية وحكاية', T[v])]
prog('aya', TF, 'آية وحكاية', 'حلقات قصيرة مع الشيخ مشاري العفاسي: آية واحدة وما وراءها من قصص.', [yt(v, clean(T[v].replace('||', '|').split('|')[1])) for v in aya])

# ---- السيرة
sf = {int(f['name'][:3]): f for f in IA['sera-saeed-kumaly']}; sv = {}
for v in Y:
    if 'سيرة الحبي' in T[v]: sv[num(T[v]) or 93] = v
    elif re.match(r'الحلقة 34- ثبات', T[v]): sv[34] = v
st = lambda t: clean(re.sub(r'\.mp3$', '', re.sub(r'^(\d+ - )?(سيرة الحبيي?ب|الحلقة)?[\s\-–:]*(الحلقة الأخيرة)?[\s\-–:]*\d*[\s\-–:.]*', '', n(t))))
prog('sira', SR, 'سيرة الحبيب ﷺ', 'السيرة النبوية كاملة في 93 حلقة، من نسبه ومولده إلى وفاته ﷺ.',
     [(yt(sv[k], st(Y[sv[k]]['title']), k, f"sera-saeed-kumaly/{sf[k]['name']}", None) if k in sv else ar('sera-saeed-kumaly', sf[k], st(sf[k]['name']), k)) | {'s': [s for a, s in [(1, 'المولد والبعثة والعهد المكي'), (18, 'الهجرة وبناء المدينة'), (27, 'غزوة بدر'), (31, 'أحد وما بين بدر والأحزاب'), (45, 'الأحزاب والحديبية'), (57, 'خيبر ومؤتة'), (68, 'فتح مكة وحنين والطائف'), (78, 'الوفود وتبوك وحجة الوداع والوفاة')] if a <= k][-1]} for k in range(1, 94)],
     'سرد متصل للسيرة النبوية في حلقات من ربع ساعة تقريبًا. لها ترتيب زمني، فالأفضل أن تُسمع من أولها.')
A = {}
for v in Y:
    m = re.match(r'الحلقة ?(\d+)', T[v])
    if m and v not in used and 'مشاهد من سيرة' not in T[v] and Y[v]['duration'] > 500: A.setdefault(int(m[1]), v)
prog('akhbar', SR, 'أخبار العرب وسيرة سيد البشر', 'أنساب العرب وأخبار رجالها وشعرائها، تمهيدًا للسيرة النبوية.', [yt(A[k], re.sub(r'^الحلقة ?\d+[\s\-:–]*(من البرنامج الجديد)?[\s….:]*', '', clean(Y[A[k]]['title'])), k) for k in sorted(A)],
     'برنامج في 30 حلقة، يبدأ بأهمية التاريخ ونسب النبي ﷺ، ثم يمضي مع القبائل: قضاعة وجهينة وإياد وغيرها، وما لأهلها من قصص وأشعار.')
M = {}
for v in reversed(list(Y)):
    if 'مشاهد من سيرة' in T[v]:
        k = num(T[v]); used.add(v); M[k] = v if k not in M or v in AUD else M[k]
prog('malik', SR, 'مشاهد من سيرة الإمام مالك', 'حلقات من ست دقائق عن حياة الإمام مالك بن أنس وعلمه وورعه.', [yt(M[k], f'الحلقة {k}', k) for k in sorted(M)], 'السلسلة في ثلاثين حلقة. الحلقات 13 و14 و15 ومن 17 إلى 20 غير موجودة على القناة، فأبقينا الترقيم الأصلي.')
prog('uswa', SR, 'أسوة حسنة', 'أخلاق النبي ﷺ: الرفق والتواضع والكرم والعفو.', [yt(v, re.sub(r'^أسوة حسنة ?\d*[\s:]*', '', clean(Y[v]['title']))) for v in 'tfFtjoM3E9Y S2eaghScVfg T1qAVHpVhEc z1GuHCTNtwI kRfAjjtui4I y_wG5mwhYFw 3k5udgRXuc4 br9FDwDyuUY aI_Bi1Oxr_0 H93R8ziots8'.split()])
prog('ibn-abi-izz', SR, 'منظومة ابن أبي العز في السيرة', 'السيرة النبوية مختصرة من خلال شرح منظومة ابن أبي العز الحنفي.', [yt('HvBVje8SpSs', 'الجزء الأول'), yt('e1WWDFG89ZI', 'الجزء الثاني')])

# ---- اللغة والأدب
prog('shanfara', AD, 'لامية العرب للشنفرى', 'شرح القصيدة الجاهلية المشهورة بيتًا بيتًا في أربعة مجالس.', [yt(v, 'المجلس ' + o) for v, o in zip(sorted((v for v in Y if 'لامية العرب' in T[v] and Y[v]['duration'] > 2400), key=lambda v: ['الأول', 'الثاني', 'الثالث', 'الرابع'].index(re.search('الأول|الثاني|الثالث|الرابع', T[v])[0])), ['الأول', 'الثاني', 'الثالث', 'الرابع'])])
prog('wardi', AD, 'لامية ابن الوردي', 'قصيدة الحكم والوصايا المعروفة: «اعتزل ذكر الأغاني والغزل».', [yt(v, f'الجزء {k}') for k, v in enumerate(['qT8fDqXRzm4', 'JZJYKsXr6H0', 'giAZmhgNPEc'], 1)])
prog('ilbiri', AD, 'منظومة الإلبيري في الأدب', 'تائية أبي إسحاق الإلبيري في الحث على العلم والزهد.', [yt(v, f'الجزء {k}') for k, v in enumerate(['r0_GE-cnGi8', 'Z88AIWmJufM', 'MHb-ofu7jcY'], 1)])
bq = {num(f['title']): f for f in IA['saed-kamli_qrtoba-audio-series-2346']}
prog('busti', AD, 'عنوان الحكم للبستي', 'شرح نونية أبي الفتح البستي: «زيادة المرء في دنياه نقصان».', [yt('hxl2sfEJHEU', sub(bq[1]['title']), a=same('hxl2sfEJHEU', 'saed-kamli_qrtoba-audio-series-2346', 0)), yt('pUKZsrNvVY8', sub(bq[2]['title']), a=same('pUKZsrNvVY8', 'saed-kamli_qrtoba-audio-series-2346', 1)), ar('saed-kamli_qrtoba-audio-series-2346', bq[3], sub(bq[3]['title']))])
prog('jawhar', AD, 'الجوهر المكنون في البلاغة', 'شرح منظومة الأخضري في علوم المعاني والبيان والبديع.', [ar('AlJawharAlMaknoune', f, f'المجلس {k}') for k, f in enumerate(files('AlJawharAlMaknoune'), 1)])

# ---- المواعظ والمحاضرات
prog('rihab', WZ, 'في رحاب رمضان', 'برنامج رمضاني في 23 حلقة، نحو ثلث ساعة للحلقة.', [ar('FiRihabRamadan', f, f'الحلقة {k}') for k, f in enumerate(files('FiRihabRamadan'), 1)])
ash = {num(re.sub('.*الحلقة', '', n(f['title']))): f for f in IA['way_212_201605']}
for v in Y:
    if 'أشذاء وأنداء' in T[v]: used.add(v)
prog('ashdha', WZ, 'أشذاء وأنداء', 'حلقات خفيفة من ربع ساعة في الأدب والأخلاق.', [ar('way_212_201605', ash[k], f'الحلقة {k}') for k in sorted(ash)], 'أول 14 حلقة من البرنامج. بقية حلقاته محجوبة على يوتيوب ولم نجد لها نسخة صوتية.')
prog('adab', WZ, 'آداب طالب العلم', 'الإخلاص، ومراتب الطلب، وأدب الاختلاف بين الفقهاء.', [ar('aadab_alKamli', f, n(f['title'])) for f in files('aadab_alKamli')])
khu = [v for v in reversed(list(Y)) if v not in used and re.search(r'خطبة', T[v]) and Y[v]['duration'] >= 480 and not re.search('البتراء|بين خطبة', T[v])]
prog('khutab', WZ, 'خطب الجمعة', 'خطب في الإيمان والأخلاق ومواسم الطاعة.', [ar('SaidAlKamaliKhotab', f, n(f['title'])) for f in files('SaidAlKamaliKhotab')] + [yt(v) for v in khu])
# left out: files already in آداب طالب العلم or on the channel
lec = [ar('MohadarateSaidAlKamali', f, re.sub(r'\s*\([^)]*[a-zA-Z][^)]*\)', '', n(f['title'])).replace(' | ', ' – ')) for f in files('MohadarateSaidAlKamali') if not f['name'].startswith(('maratib', 'olamaa', 'ani_al_film', 'wassatiya_fi'))]
ly = [v for v in reversed(list(Y)) if v not in used and Y[v]['duration'] >= 1200]
for v in ly: assert not re.search('مجالس الموطأ', T[v]), T[v]
prog('lectures', WZ, 'محاضرات ولقاءات', 'محاضرات مستقلة في بلدان مختلفة ومقاطع مطولة، كل واحدة في موضوع.', lec + [yt(v) for v in ly], 'محاضرات لا يربطها تسلسل: في التربية والشباب، والوسطية والخلاف، والسنة والسيرة، وتراجم الصحابة. اختر منها ما شئت.')

# ---- المقاطع القصيرة: تصنيف بالكلمات، أول قاعدة مطابقة تفوز
W = lambda s: re.compile(r'(?<![\u0621-\u064a])(?:[وفبلك]?(?:ال|لل)?)(?:' + s + r')(?![\u0621-\u064a])')
RULES = [
 ('c-lugha', 'فوائد لغوية وشعر', 'معاني الكلمات، والنحو، وأبيات وقصائد وأخبار الشعراء.', r'لغوي|لغوية|لغة|لسان|شعر|شعرية|شاعر|شعراء|شعره|قصيدة|قصائد|أبيات|ابيات|بيتا?|فرزدق|جرير|أخطل|متنبي|ا?مرؤ|نحو|نحوي|نحوية|إعراب|صرف|حطيئة|بلاغة|عرب|عربية|معلقة|سيبويه|هجاء|خنساء|رثاء|مدح|معنى كلمة|معاني كلمة|معنى|معاني|كلمة|حرف|فعل|قافية|أدباء|لحن|اسم|جمع|تصغير'),
 ('c-ramadan', 'رمضان والصيام', 'أحكام الصيام، وفضل العشر وليلة القدر، وكلمات في الاستعداد للشهر.', r'رمضان|صيام|صوم|صائم|صائمين|أصوم|سحور|تسحروا|إفطار|إفطارك|فطر|ليلة القدر|تراويح|عشر الأواخر|اعتكاف|إعتكاف|عاشوراء|شعبان|شوال'),
 ('c-usra', 'الزواج والأسرة والوالدين', 'اختيار الزوج، وحسن العشرة، وبر الوالدين، وتربية الأبناء.', r'زواج|زوج|زوجة|زوجته|زوجها|زوجات|أزواج|يتزوج|تتزوج|متزوج|تزوج|امرأة|مرأة|نساء|والدين|والديك|والد|والدة|والدتي|أبناء|أبناءك|أولاد|أسرة|طلاق|طلق|حجاب|بنات|أمك|أمه|أمي|تربية|رحم الأقارب|صلة الرحم|خطبة|عروس|مهر'),
 ('c-fiqh', 'فتاوى وأحكام', 'أجوبة قصيرة في الصلاة والزكاة والجنائز والمعاملات.', r'حكم|أحكام|يجوز|تجوز|جواز|زكاة|زكاته|نصاب|صلاة|صلوات|صلاته|يصلي|تصلي|وضوء|غسل|يغسل|تيمم|مسح|حج|عمرة|أضحية|نذر|مذهب|مذاهب|فتوى|فتاوى|ربا|بيع|قرض|حرام|حلال|بدعة|عيد|عيدين|جنابة|سجود|سهو|سجدتا|أذان|فقه|فقهاء|اختلاف|جنازة|جنائز|ميت|مسألة|مسبوق|قبلة|مساجد|مسجد|استسقاء|إستسقاء|قنوت|وتر|ركعة|ركعتي|جمعة|تصوير|بول|نجاسة|سترة|موسيقى|لباس|وصية|إرث|ارث|طهارة|طهور|رخصة'),
 ('c-nabi', 'مع النبي ﷺ', 'مواقف من رحمته وتواضعه وشمائله، ومشاهد من سيرته.', r'رسول|رسول الله|رسولنا|نبي|نبينا|ﷺ|إسراء|غزوة|حبيب المصطفى|مولد|هجرة|محمد صلى|شفاعة'),
 ('c-siyar', 'صحابة وأعلام وتاريخ', 'تراجم الصحابة والعلماء، ومواقف الخلفاء، وأحداث من التاريخ.', r'صحابي|صحابية|صحابة|رضي الله|ترجمة|خطاب|عمر بن|عثمان|علي بن|معاوية|خالد بن|حجاج|خليفة|خلفاء|هارون|تابعي|تابعين|بخاري|مالك|شافعي|حنيفة|أحمد بن|أندلس|تاريخ|بربر|أمازيغ|معركة|موقعة|قائد|تيمية|ابن|أبو|أبي|بن|بنت|خوارج|ملك|قريش|فاروق'),
 ('c-quran', 'آيات وتفسير', 'وقفات قصيرة مع آيات من القرآن وعلومه.', r'تفسير|تعالى|قرآن|قران|سورة|آية|آيات|فاتحة|مصحف|تلاوة|موسى|إبراهيم|يوسف'),
 ('c-ilm', 'العلم وطلبه', 'نصائح لطلاب العلم، وفضل العلماء، وفوائد في الحديث.', r'علم|علوم|علماء|عالم|طالب|طلبة|طلاب|طلب|كتاب|كتب|حفظ|يحفظ|دراسة|دراستي|حديث|أحاديث|شيخه|تدريس|مدرسة'),
 ('c-qisas', 'قصص وطرائف', 'حكايات فيها عبرة، ومواقف طريفة من المجالس.', r'قصة|قصته|قصص|طرائف|طريف|طريفة|طرفة|ا?إ?ضحك|نوادر|حكاية|مضحكة|مضحك|نكتة|أحمق|أعرابي|رجل'),
 ('c-mawaiz', 'مواعظ ورقائق', 'كلمات في الإخلاص والدعاء والصبر والرزق وحقيقة الدنيا.', r'دنيا|آخرة|آخرتك|قلب|قلوب|قلبك|قلبه|دعاء|موعظة|مواعظ|رزق|رزقك|تحزن|حزن|صبر|ذنوب|ذنوبك|ذنب|توبة|جنة|نار|موت|قبر|قيامة|إخلاص|اخلاص|تقوى|نصيحة|نصائح|وصية|كلام من ذهب|مؤثر|مؤثرة|استغفار|إستغفار|ذكر|شكر|نعمة|نعم|تواضع|كبر|غيبة|حسد|غفلة|غفلتها|يغفل|خلق|أخلاق|حسنة|طاعة|معصية|بلاء|ابتلاء|توكل|توفيق|رحمة|رحم|كرم|صدقة|وقت|عمر|حياتك|حياة|همم|هموم|تيأس|يأس|نفس|نفسك|ربك|عبادة|شيطان|إبليس|الله'),
 ('c-misc', 'فوائد متنوعة', 'مقاطع لم تدخل تحت موضوع واحد مما سبق.', None)]
RX = [(r[0], W(r[3]) if r[3] else None) for r in RULES]; box = collections.defaultdict(list)
for v in Y:
    if v in used: continue
    t = clean(Y[v]['title'])
    box[next(k for k, r in RX if not r or r.search(t))].append(v)
for id, title, desc, _ in RULES: prog(id, CL, title, desc, [yt(v) for v in box[id]])

ids = [e['v'] for p in P for e in p['eps']]; dup = [k for k, c in collections.Counter(ids).items() if c > 1]; assert not dup, dup
assert all(e['t'] and e['d'] for p in P for e in p['eps']), [e for p in P for e in p['eps'] if not e['t'] or not e['d']]
for p in P:
    if not p['topics']: del p['topics']
LATER = {'muwatta', 'jami'}  # built, but left out of the page for now at the owner's wish; empty this set to bring them back
P = [p for p in P if p['id'] not in LATER]
with open(OUT, 'w') as f:
    f.write('// Generated by tools/build.py\nconst PROGRAMS = [\n' + ',\n'.join(json.dumps(p, ensure_ascii=False, separators=(',', ':')) for p in P) + '\n];\n')
if __name__ == '__main__':
    for p in P:
        x = [e.get('n', i + 1) for i, e in enumerate(p['eps'])]
        print(p['id'], len(x), f"audio {sum('a' in e for e in p['eps'])}", f"{sum(e['d'] for e in p['eps'])//3600}h", 'gaps %s' % [i for i in range(x[0], x[-1]) if i not in x][:20])
    print('episodes', len(ids), 'channel videos not listed', len(set(Y) - set(ids)))
