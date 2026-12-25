# The programmes of the sheikhs built by sheikhs.py
TF, SR, AQ, FQ, WZ, JM = 'التفسير', 'السيرة والتاريخ', 'العقيدة والدار الآخرة', 'الحديث والفقه', 'التزكية والأخلاق', 'البرامج الجامعة'
N9 = 'nabulsi2009'
def nab(*a, **k): prog('nabulsi', 'nb', *a, **k)
def aym(*a, **k): prog('ayman', 'ay', *a, **k)
def sha(*a, **k): prog('shaarawi', 'sh', *a, **k)
lesson = lambda f, k: f'الدرس {k}'
y2 = lambda f, k=0: re.sub(r'\s+(للدكتور|للدنتور|لدكتور|للد)\b.*$', '', re.sub(r'^y2mate\.com - ', '', base(f)))

# ---- النابلسي
def tafsir():
    """one lesson for each place (sura, number): the clear copy first, the site's own small copy where that one has a hole"""
    P = [re.sub('[أإآ]', 'ا', x) for x in SURA]; got, lost = {}, {}
    for f in files('Tafseer-Nabulsi'):
        b = base(f); m = re.search(r'سورة (.+?) *(?:[-(].*)?\d*$', b); name = re.sub('[أإآ]', 'ا', re.sub(r'[ \d]+$', '', m[1])) if m else ''
        su = P.index(name) + 1 if name in P else int(re.match(r'\d+', f['name'].split('/')[1])[0])
        m = re.search(r'الدرس\(0?(\d+)-', b) or re.fullmatch(r'()?(\d+)', b) or re.search(r'\( *(\d+) ', b) or re.search(r'(\d+)$', b) if not re.search(r'الايات|الآيات \d+ - \d+$', b) or 'الدرس(' in b else None
        k = int((m[2] if m.re.groups > 1 else m[1])) if m else 0 if re.search('الآيات', b) else 1
        about = re.search(r'60\) ?(?:تفسير ?)?(.*)', b); e = ar('Tafseer-Nabulsi', f, f"{'سورة ' + SURA[su-1]} {k}" + (': ' + re.sub(r'(?<=\d)ـ', '-', about[1]).replace(' ،', '،') if about else ''), f'{su}. {SURA[su-1]}')
        if not k: lost[su] = e
        else: got.setdefault((su, k), e)
    for su, e in lost.items():
        k = next(k for k in range(1, 99) if (su, k) not in got); e['t'] = e['t'].replace(' 0', f' {k}'); got[su, k] = e
    old = collections.defaultdict(list)
    for f in files(N9, r'^03quran/1friday/'): old[int(f['name'].split('/')[2][:3])].append(f)
    for su, L in old.items():
        for j, f in enumerate(L, 1):
            m = re.search(r'(\d+)\.mp3$', f['name'], re.I); k = int(m[1]) if m and '-' not in f['name'].split('/')[-1][:5] and su != 17 and su != 26 and su != 46 and len(L) > 1 else j
            if su == 8: continue  # the clear copy has more
            if (su, k) not in got: got[su, k] = ar(N9, f, f'سورة {SURA[su-1]} {k}', f'{su}. {SURA[su-1]}')
    n1 = collections.Counter(su for su, k in got)
    for (su, k), e in got.items():
        if n1[su] == 1: e['t'] = f'سورة {SURA[su-1]}'
    holes = [(su, k) for su in range(1, 115) for k in range(1, max([k for s, k in got if s == su] or [1]) + 1) if (su, k) not in got]; print('   tafsir holes', holes)
    return [got[x] for x in sorted(got)]
nab('tafsir', TF, 'تفسير القرآن الكريم', 'القرآن كاملًا من الفاتحة إلى الناس، سورة بعد سورة.', tafsir(), 'درس متصل من أول القرآن إلى آخره. اختر السورة ثم الدرس، أو ابدأ من الفاتحة ودعه يمضي.')
after = lambda sep: lambda t: re.split(sep, t)[-1]
yt_name = lambda t: re.sub(r'\s*[-/\\]*\s*(الدكتور |د\.)?(محمد )?(راتب )?النابلسي\s*$', '', re.split(r'\s(?:-|\\\\|//|\\)\s', re.sub(r'\( *(\d+) *\\+ *\d+ *\)?', r' \1', re.sub(r'^(د\.)?(محمد راتب )?(د\.)?النابلسي\s*(-|\\+|/+)\s*', '', t)))[-1])
nab('madarij', WZ, 'مدارج السالكين', 'منازل السائرين إلى الله في مئة درس: التوبة، والإنابة، والتوكل، والرضا.', lend(arch(N9, lesson, r'2madarg/'), 'madarij', yt_name), 'شرح كتاب ابن القيم منزلةً منزلة.')
nab('awlad', WZ, 'تربية الأولاد في الإسلام', 'مسؤولية التربية: الإيمان والخُلق والعقل والقدوة والعقوبة.', arch(N9, lesson, r'07tarbia/3awlad/'))
nab('awlad2', WZ, 'تربية الأولاد: السلسلة الثانية', 'دروس لاحقة في تربية الأولاد.', arch(N9, lesson, r'07tarbia/4awlad/'))
nab('huquq', WZ, 'الحقوق', 'حق الزوجة والزوج، والآباء والأبناء، والمسلم، والطريق.', arch(N9, lambda f, k: {'Wife': 'حق الزوجة', 'Husband': 'حق الزوج', 'Father': 'حق الآباء', 'Sons': 'حق الأبناء', 'Moslim': 'حق المسلم', 'Road': 'حق الطريق'}[re.match(r'[A-Za-z]+', base(f))[0]] + ' ' + base(f)[-1], r'07tarbia/1hokok/'))
nab('qulub', WZ, 'علم القلوب', 'أحوال القلب مع الله: الحكمة، والشكر، والذكر، وحسن الظن.', arch('Qolob01', lambda f, k: re.sub(r'^الدرس \(.*?\) ?:? ?', '', tag(f))))
nab('fawaid', WZ, 'كتاب الفوائد لابن القيم', 'شرح فصول من كتاب «الفوائد».', arch('islami-93_202504', lambda f, k: re.sub(r'\s*\.\..*$|\s*(للشيخ|للدكتور).*$', '', base(f))))
nab('akhlaq', WZ, 'الأخلاق المذمومة', 'أدواء النفس والسلوك وعلاجها.', lend(arch('Nabulsionline6d', lesson), 'akhlaq', yt_name))
nab('subul', WZ, 'سبل الوصول وعلامات القبول', 'سبعون حلقة في الطريق إلى الله: الفرار إليه، والرحمة، والإخلاص.', tube('subul', yt_name)[::-1])
nab('asma', AQ, 'أسماء الله الحسنى', 'اسم من أسماء الله في كل درس: معناه، وأدلته، وأثره في حياة المؤمن.', arch('99-names-of-allah-nabulsi', lambda f, k: re.sub(r'من اسماء الله الحسنى |للشيخ.*', '', tag(f))))
nab('asma1', AQ, 'أسماء الله الحسنى: السلسلة الأولى', 'الشرح القديم، من الملك والقدوس إلى الصبور، في مئة درس.', arch('MostBeautifulNames', lambda f, k: re.sub(r'^\d+ ?-? ?', '', base(f))), 'تسجيلات قديمة، فالصوت فيها أقل صفاءً من السلسلة الأخرى.')
nab('aqida', AQ, 'العقيدة الإسلامية', 'أصول الإيمان بالله ورسله وكتبه واليوم الآخر، في 63 درسًا.', lend(arch('Nablsi_akida', lesson), 'aqida', lambda t: re.split(r'\s*-?\s*الدرس', t)[0]))
nab('tahawiya', AQ, 'شرح العقيدة الطحاوية', 'متن الإمام الطحاوي في عشرين درسًا.', arch('Nablsi_TAHAW', lesson))
nab('aqida-qs', AQ, 'العقيدة من القرآن والسنة', 'أربعون درسًا في العقيدة من نصوص الوحي.', arch('Nablsi_akida-q-s', lesson))
nab('ijaz', AQ, 'العقيدة والإعجاز', 'أدلة الإيمان مع آيات الله في الكون والإنسان.', arch('Nablsi_akidaeaajaz', lesson))
nab('haqaiq', AQ, 'حقائق الإيمان والإعجاز', 'حقائق إيمانية وشواهد من الكون.', arch('Nablsi_Haqaeq_Emaneaajaz', lesson))
nab('akhir', AQ, 'الإيمان باليوم الآخر', 'الموت والبرزخ والبعث والحساب.', arch('458041', lesson))
nab('jinn', AQ, 'الجن والسحر', 'سبعة دروس في عالم الجن والسحر والوقاية منهما.', arch('Nablsi_Jinnseher', lesson))
SH = 'سيرته|نظافته|تجمّله|أكله 1|أكله 2|علمه|خُلقه|انبساطه|مباسطته|ملاطفته|زيارته|حلمه|كرمه|صبره|رحمته 1|رحمته 2|حياته|محبته|خوفه|منطقه|صفاته|أدبه|مشاورته|وقاره|أسماؤه|الدرس 26|عبادته|منهجه|دعاؤه|أدعيته|الدعاء|الدرس 32'.split('|')
nab('shamail', SR, 'شمائل النبي ﷺ', 'خَلقه وخُلقه: حلمه، وكرمه، ورحمته، وصبره، ودعاؤه.', arch('AlShmael', lambda f, k: SH[k - 1]))
nab('fiqh-sira', SR, 'فقه السيرة النبوية', 'السيرة ودروسها في 57 مجلسًا.', arch(N9, lesson, r'05seera/9fiqhsera/'))
KH = {'ABOBAKR': (1, 'أبو بكر الصديق'), 'OMAR': (2, 'عمر بن الخطاب'), 'OSMAN': (3, 'عثمان بن عفان'), 'ALI': (4, 'علي بن أبي طالب')}; kh = lambda f: KH[re.match('[A-Z]+', base(f))[0]]
nab('khulafa', SR, 'الخلفاء الراشدون', 'أبو بكر وعمر وعثمان وعلي رضي الله عنهم، في 23 درسًا.', arch(N9, lambda f, k: f'{kh(f)[1]} {base(f)[-1]}', r'05seera/Rashiden/', order=lambda f: (kh(f)[0], base(f))))
nab('sahaba', SR, 'سيرة الصحابة', 'صحابي في كل درس: أبو أيوب، وأبو ذر، وسلمان، وحذيفة، وسراقة.', [e for e in arch('y-2mate.com_20210408_1208', lambda f, k: re.sub(r'^قصة (الصحابي )?(الجليل )?(سيدنا|سبدنا)? ?', '', y2(f))) if 'أبو بكر' not in e['t']])
nab('ummahat', SR, 'أمهات المؤمنين وبنات النبي ﷺ', 'خديجة، وعائشة، وحفصة، وأم سلمة، وفاطمة الزهراء.', [e for e in arch('y-2mate.com_20210408', lambda f, k: re.sub('^السيدة ', '', y2(f))) if '(1)' not in e['v']])
nab('tabiin', SR, 'سيرة التابعين', 'الحسن البصري، وسعيد بن جبير، وشريح، وعمر بن عبد العزيز.', arch('y-2mate.com_20210408_1317', lambda f, k: re.sub(r'^قصة التابعي سيدنا ', '', y2(f))))
nab('aimma', SR, 'الأئمة الأربعة', 'أبو حنيفة، ومالك، والشافعي، وأحمد.', arch(N9, lambda f, k: {'abu-han': 'الإمام أبو حنيفة', 'malik': 'الإمام مالك', 'chafi-1': 'الإمام الشافعي 1', 'chafi-2': 'الإمام الشافعي 2', 'hanbal-1': 'الإمام أحمد بن حنبل 1', 'hanbal-2': 'الإمام أحمد بن حنبل 2'}[base(f)], r'05seera/Aimma', order=lambda f: 'amch'.index(base(f)[0])))
nab('qudsi', FQ, 'الأحاديث القدسية', 'ثلاثون حديثًا قدسيًا وشرحها.', arch('y-2mate.com_20210408_1259', lambda f, k: re.sub(r'^الحديث القدسي ', '', y2(f))))
nab('ithaf', FQ, 'إتحاف المسلم', 'شرح أحاديث من «إتحاف المسلم» في 44 حلقة.', arch('Ithaf01', lesson))
nab('zawaj', FQ, 'الزواج', 'أحكام الزواج وآدابه في عشرة دروس.', arch(N9, lesson, r'06fokoh/05zawag/'))
nab('maqasid', JM, 'مقاصد الشريعة', 'مقاصد الإسلام في العبادات والمعاملات، في 26 حلقة.', arch('maqasid_shar3', lambda f, k: f'الحلقة {k}'))
nab('aql', JM, 'عقل وقلب', 'برنامج في 77 حلقة بين الفكر والإيمان.', arch('alfirdaous.com_RatebAlNabulsi_AaklWaQalb', lambda f, k: f'الحلقة {k}'))
nab('qawanin', JM, 'قوانين القرآن', 'سنن الله في الناس كما يقررها القرآن.', arch('Qawanine_Al9or2ane', lambda f, k: f'الحلقة {k}'))
nab('anwar', JM, 'أنوار القرآن', 'وقفات مع آيات القرآن في 56 حلقة.', arch('alfirdaous.com_RatebAlNabulsi_AnwarAlQuoran', lambda f, k: f'الحلقة {k}'))
nab('manhaj', JM, 'الإسلام منهج حياة', 'الصحة، والوقت، والأسرة، والاقتصاد، والتعاون في الإسلام.', arch('aa_121_201607', lambda f, k: re.sub(r'\s*-* ?الشيخ (محمد|النابلسي).*$', '', tag(f)).replace('((', '').replace('))', '')))
nab('afala', JM, 'أفلا تبصرون', 'ثمار الإيمان، وقيمة الوقت، وآيات الله في الكون.', tube('afala', yt_name)[::-1])
nab('sanurihim', JM, 'سنريهم آياتنا', 'الإعجاز العلمي في خلق الإنسان والحيوان والكون.', tube('sanurihim', lambda t: re.sub(r'^الاعجاز العلمي ?-? ?', '', re.sub(r' ?- ?(د\.|الدكتور )النابلسي$', '', t)))[::-1])

# ---- أيمن عبد الرحيم
FK, TR, NF, LG = 'الوعي والفكر', 'السيرة والتاريخ', 'النفس والأسرة', 'اللغة والقرآن'
lec = lambda f, k: f'المحاضرة {k}'
aym('wai', FK, 'تأسيس وعي المسلم المعاصر', 'الدورة الأشهر للمهندس أيمن، في تسع محاضرات.', arch('islami-2429', lec))
aym('wai2', FK, 'تأسيس وعي المسلم المعاصر: دورة ثانية', 'إلقاء آخر للدورة أوسع من الأول، في 12 محاضرة.', arch('07_20191120', lec))
aym('tasis', FK, 'التأسيس المعرفي', 'كيف نبني معرفتنا: العلم ومصادره ومناهجه، في مستويين و15 محاضرة.', arch('islami-2430', lec, sect=None))
ORD = 'خريطة العلوم|مفهوم العلم|النحو|الصرف|العروض|البلاغة|التذوق|اللسانيات|القيم'.split('|')
aym('islamiya', FK, 'مدخل إلى العلوم الإسلامية', 'خريطة العلوم، والنحو، والصرف، والبلاغة، والعروض.', arch('islami-2424', lambda f, k: re.sub(r' العلوم اللغوية$', '', base(f)), order=lambda f: next((i for i, w in enumerate(ORD) if w in base(f)), 9)))
OI = ['مدخل إلى الفلسفة', 'إستكمال مدخل إلى الفلسفة', 'علم النفس 1', 'لعلم النفس 1', 'علم النفس 2', 'مدخل إلى التاريخ 1', 'إستكمال مدخل إلى التاريخ', 'أنواع المؤرخ']
aym('insaniya', FK, 'مدخل إلى العلوم الإنسانية', 'الفلسفة، وعلم النفس، والتاريخ وفلسفته.', arch('islami-2423', lambda f, k: re.sub(r' م أيمن.*', '', base(f)).replace('إستكمال', 'استكمال'), order=lambda f: next((i for i, w in enumerate(OI) if base(f).startswith(w) or w in base(f) and 'النفس' in w), 9)))
SQ = ['بين الفكر', 'بره الصندوق ح2 أ', 'والتحضر1', 'والتحضر2', 'الإصلاح', 'التاريخ الإسلامي', 'مجتمع بلا', 'القابلية', 'لماذا نعلم']  # in the order they went out; the item holds each one twice
aym('sanduq', FK, 'برة الصندوق', 'التخلف والتحضر، والقابلية للاستعمار، ومجتمع بلا مدارس.', [ar('islami-2427', next(f for f in files('islami-2427') if w in base(f)), 'الحلقة 2' if 'ح2' in w else re.sub(r'[ -]*(برة|بره) الصندوق.*', '', base(next(f for f in files('islami-2427') if w in base(f))))) for w in SQ])
aym('kayfa', FK, 'كيف أتعلّم؟ ماذا أتعلّم؟', 'من أين يبدأ طالب المعرفة، وكيف يرتب طريقه.', tube('kayfa', lambda t: re.sub(r'.*\| ', '', re.sub(r' ?- (مهندس )?أيمن.*', '', t)).replace(' 0', ' ') if '|' in t else 'ندوة: من هنا نبدأ' if 'من هنا' in t else re.sub(r' ?- (مهندس )?أيمن.*', '', t), order=lambda t: ('المحاضرة' not in t, t)))
aym('sira', TR, 'السيرة النبوية: العهد المكي', 'العهد المكي ودروسه في ست محاضرات.', arch('islami-2425', lec))
aym('khulafa', TR, 'سيرة الخلفاء الراشدين', 'أبو بكر وعمر وعثمان وعلي رضي الله عنهم.', arch('islami-2431', lec))
aym('umawi', TR, 'تاريخ الدولتين الأموية والعباسية', 'قيام الدولتين وأحداثهما في ست محاضرات.', arch('06_20191120_201911', lec))
aym('tarikh', TR, 'مدخل لدراسة التاريخ الإسلامي', 'كيف نقرأ التاريخ: مصادره ومناهجه وأخطاء كتابته.', arch('09_20191120_20191120', lec))
aym('ashara', TR, 'العشرة المبشرون بالجنة', 'دورة مشتركة مع الشيخ أنس السلطان.', tube('ashara', lambda t: re.sub(r'^.*?\| ', '', t).replace('مهندس أيمن عبدالرحيم', 'م. أيمن عبد الرحيم').replace('المحاضرة 0', 'المحاضرة ')))
aym('nafs', NF, 'علم النفس', 'مبادئه، ومدارسه، والشخصية، والاضطرابات، في 11 محاضرة.', arch('islami-2434', lec))
aym('bayt', NF, 'البيت المسلم', 'الاختيار، والزواج، وإدارة البيت، والتربية.', arch('islami-2421', lec))
aym('bayt2017', NF, 'البيت المسلم: دورة 2017', 'دورة مشتركة مع الشيخ عماد الدين صلاح.', arch('01_20220206_20220206_1542', lambda f, k: f"المحاضرة {k}: {'الشيخ عماد الدين صلاح' if 'عماد' in base(f) else 'م. أيمن عبد الرحيم'}"))
aym('lughawi', LG, 'الوعي اللغوي', 'اللغة والهوية، واللغة والاستعمار، واللغة والطفل.', arch('islami-2436', lambda f, k: re.sub(r'^\d+ ', '', base(f)), r'/?[1-9] '))
aym('lugha', LG, 'مدخل إلى علم اللغة', 'مبادئ علم اللغة في تسع محاضرات.', tube('lugha', lambda t: 'المحاضرة ' + str(int(re.match(r'\d+', t)[0])), order=lambda t: t))
aym('judhur30', LG, 'الثلاثون جذرًا الأكثر شيوعًا في القرآن', 'أربع محاضرات في جذور كلمات القرآن.', arch('islami-2422', lambda f, k: re.sub(r'^\d+ جذر ?(الجذر)? ?', '', base(f)).replace('ألهقولكون', 'أله، قول، كون').replace('ربب أمن علم', 'ربب، أمن، علم').replace('أتى قوم كفر بين', 'أتى، قوم، كفر، بين')))
aym('judhur', LG, 'جذور قرآنية', '29 حلقة متصلة، نحو أربع دقائق للحلقة: جذر ومعناه.', [e for e in arch('30_20210223', lambda f, k: re.sub(r'^جذور قرآنية ?_? ?\(?\d+\)? ?|جذور قرآنية ?\(\d+\) ?| ?- أيمن.*', '', base(f)), order=lambda f: int(re.search(r'\( ?(\d+)', base(f))[1])) if '(1).mp3' not in e['v']])

# ---- الشعراوي
EN = 'introduction|Fatihah|Baqarah|Imran|Nisa|Maidah|Anam|Araf|Anfal|Taubah|Yunus|Hood|Yusuf|Rad|Ibr|Hijr|Nahl|Isra|Kahf|Maryam|Ta-?Ha|Anbi|Hajj|Mu.?min|Nur|Furqan|Shu|Naml|Qasas|Ankab|Rum|Luqman|Sajdah|Ahzab|Saba|Fatir|Ya|Saff|Sad|Zumar|Gha|Fuss|Shura|Zukh|Dukh|Jath|Ahqaf|Muham|Fath|Huj|Qaf|Dhar|Tur|Najm|Qamar|Rahman|Waq|Hadid|Muja|Hashr|Mumta'.split('|')
def khawatir():
    out = []; c = collections.Counter()
    for f in files('ep-012.-al.-baqarah.-8-11', r'^\d{3}-'):
        su = int(f['name'][:3]); b = base(f); c[su] += 1; m = re.search(r'(\d{1,3}) ?- ?(\d{1,3})(?=$|-| )', b) or re.search(r'(?<!EP)(?<!\d)(\d{1,3})()$', re.sub(r'^EP\w*?\d+[.-]', '', b)); nm = 'المقدمة' if su == 0 else 'جزء عمّ' if su == 78 else 'سورة ' + SURA[su-1]
        a = [int(x) for x in m.groups() if x] if m and su not in (0, 1, 78) else []; a = a if len(a) == 1 or a and a[0] <= a[1] else a[:1]
        t = f'{nm} {c[su]}' + ('' if not a else f': الآية {a[0]}' if len(a) == 1 or a[0] == a[1] else f': الآيات {a[0]}–{a[1]}')
        out.append(ar('ep-012.-al.-baqarah.-8-11', f, t, nm if su in (0, 78) else f'{su}. {SURA[su-1]}'))
    return out
sha('khawatir', TF, 'خواطر الشعراوي: تفسير القرآن', 'التفسير المتصل من الفاتحة، سورة بعد سورة، بصوت نقي من الأشرطة الأصلية.', khawatir(), 'من الفاتحة إلى سورة الممتحنة، ثم جزء عمّ. وما بين الممتحنة وجزء عمّ لم نجده في أي نسخة من التسجيلات.')
QN = {'intro': 'مقدمة', 'adam': 'آدم', 'edress': 'إدريس', 'noha': 'نوح', 'hud': 'هود', 'salah': 'صالح', 'ebraheem': 'إبراهيم', 'lout': 'لوط', 'ismaeel': 'إسماعيل', 'yusf': 'يوسف', 'shooeib': 'شعيب', 'ayuob': 'أيوب', 'zoelkfl': 'ذو الكفل', 'yuns': 'يونس', 'mosaa': 'موسى وهارون', 'dawood': 'داود', 'soliman': 'سليمان', 'zak': 'زكريا ويحيى', 'isaa': 'عيسى'}
part = lambda f: tuple(int(x) for x in re.findall(r'\d+', base(f))[:2])
def tapes(i, name): return arch(i, lambda f, k: tag(f), sect=lambda f: f'{name} {part(f)[0]}', order=part, least=20)
sha('qisas', SR, 'قصص الأنبياء', 'من آدم إلى عيسى عليهم السلام، في 41 ساعة.', arch('yusr-shaarawy-audio-tafseer', lambda f, k: re.sub('^[a-z]+( [a-z]+)?', lambda m: QN[m[0].split()[0]], base(f)), r'programs/kasas/', order=lambda f: (list(QN).index(re.match('[a-z]+', base(f))[0]), base(f))))
sha('qutuf', SR, 'قطوف من السيرة النبوية', 'السيرة موضوعًا موضوعًا، في فقرات متصلة.', tapes('Islamic_Tape-259_uP_bY_mUSLEm', 'القسم'))
PL = {1: 'الشهادة', 2: 'الصلاة', 3: 'الصيام', 4: 'الزكاة', 5: 'الحج'}
def pillar(f):  # qa<pillar><tape>_<part>; the tapes on zakah are filed after those on fasting
    a, b = re.search(r'qa(\d+) (\d+)', base(f)).groups(); p, t = int(a[0]), int(a[1:]); return (4 if p == 3 and t >= 5 else p), t, int(b)
sha('arkan', FQ, 'أركان الإسلام', 'الشهادة، والصلاة، والزكاة، والصيام، والحج.', arch('Islamic_Tape-236_uP_bY_mUSLEm', lambda f, k: tag(f), sect=lambda f: PL[pillar(f)[0]], order=pillar, least=20))
sha('maraa', FQ, 'المرأة في القرآن الكريم', 'مكانة المرأة وحقوقها وأحكامها في القرآن.', tapes('Islamic_Tape-242_uP_bY_mUSLEm', 'القسم'))
sha('yahud', TF, 'اليهود في القرآن', 'تاريخ بني إسرائيل وأخبارهم كما قصّها القرآن.', tapes('Islamic_Tape-243_uP_bY_mUSLEm', 'القسم'))
sha('wasaya', FQ, 'من وصايا الرسول ﷺ', 'وصايا النبي ﷺ وشرحها في 28 حلقة.', arch('Islamic_Tape-255_uP_bY_mUSLEm', least=30))
sha('alif', JM, 'من الألف إلى الياء', 'حوار متصل عن حياة الشيخ وفكره، في أربع ساعات.', arch('Islamic_Tape-253_uP_bY_mUSLEm', lambda f, k: f'الجزء {k}'))
sha('din', JM, 'الدين والحياة', 'أحاديث متصلة في الإيمان وشؤون الحياة.', arch('yusr-shaarawy-audio-tafseer', lambda f, k: f'الشريط {part(f)[0]}، الجزء {part(f)[1]}', r'programs/aldeen'))
