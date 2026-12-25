# The list of Sheikh Al-Maghamsi's programmes, read by maghamsi.py
TF, SR, AQ, FQ, AD, JM = 'التفسير', 'السيرة والتاريخ', 'العقيدة والدار الآخرة', 'الحديث والفقه', 'اللغة والأدب', 'البرامج الجامعة'
SURA = 'الفاتحة البقرة عمران النساء المائدة الأنعام الأعراف الأنفال التوبة يونس هود يوسف الرعد إبراهيم الحجر النحل الإسراء الكهف مريم طه الأنبياء الحج المؤمنون النور الفرقان الشعراء النمل القصص العنكبوت الروم لقمان السجدة الأحزاب سبأ فاطر يس الصافات ص الزمر غافر فصلت الشورى الزخرف الدخان الجاثية الأحقاف محمد الفتح الحجرات ق الذاريات الطور النجم القمر الرحمن الواقعة الحديد المجادلة الحشر الممتحنة الصف الجمعة المنافقون التغابن الطلاق التحريم الملك القلم الحاقة المعارج نوح الجن المزمل المدثر القيامة الإنسان المرسلات النبأ النازعات عبس التكوير الانفطار المطففين الانشقاق البروج الطارق الأعلى الغاشية الفجر البلد الشمس الليل الضحى'.split()
SURA = [plain(s) for s in SURA]
tail = lambda t, k, f: re.sub(rf' {k}$', '', t)  # the uploader's own number at the end of a title
def mushaf(e):
    w = re.findall(r'[\u0621-\u064a]+', plain(e['t']).replace('ال عمران', 'عمران')); k = next((SURA.index(x) for x in w if x in SURA), 999); m = re.search(r'(\d+)\s*$', e['t']); return k, int(m[1]) if m else 0

def more(eps, i, k, names):  # episodes the channel lacks, from an archive.org item: {a word of the uploader's title: the title here}
    return eps + [ar(i, next(f for f in files(i) if w in label(f)), t) for w, t in names.items()]
V = {x['id']: x for x in json.load(open(C + '/videos.json'))['entries']}
def videos(names): return [ep(v, t, V[v]['duration']) for v, t in names.items()]
# ---- التفسير
prog('durus', TF, 'تأملات قرآنية: دروس السور', 'وقفات مطولة مع آيات من 38 سورة، على ترتيب المصحف.', arch('taamolat_salih_mghamsi_Up_By_imaddinlmoslim', nums=False, order=mushaf,
     title=lambda t, k, f: re.sub(r'\s*[-_]?\s*(\d)$', r' \1', re.sub(r'^(تأملات ف[يى]|أيات من) ', '', t).strip())), 'يختار الشيخ من كل سورة آيات ويقف عندها. الدروس مرتبة هنا على ترتيب المصحف.')
def near(h, x):  # the library's run is in broadcast order; the length must agree
    assert abs(sec(h[1]['length']) - x['duration']) < 130, (h[2], x['title']); return f"{h[0]}/{h[1]['name']}"
KF = dict(zip(range(1, 7), shelf(29618, 29623)))
prog('mahasin', TF, 'محاسن التأويل', 'تفسير متصل لسور طه والنور والأحزاب والكهف والأنعام وغيرها.', sorted(yt('mahasin', (), 'محاسن التاويل', 900, nums=False, sound=lambda x, no: (lambda m: near(KF[int(m[1])], x) if m else find(x['duration'], x['title'], None, [('Ma7assen-ta2weel_Mghamsi-mp3', True)], 'محاسن التاويل'))(re.search(r'الكهف ?(\d)', x['title'])),
     title=lambda t, k, x: re.sub(r'[\s\-"،]*\(?(\d+)\)?$', r' \1', re.sub(r'^تفسير | - الشيخ.*', '', re.sub(r'\s*(من )?برنامج.*$', '', n(x['title']).replace('محاسن التأويل', '').replace('{', '').replace('}', '').replace('"', '') if 'الحلقة' not in x['title'] else re.sub(r'\s*(من )?برنامج.*?(?=-)|الحلقة|["()]|محاسن التأويل|- ?الشيخ.*', '', n(x['title'])).replace(' - ', ' ')).strip(' -'))).strip()), key=mushaf))
prog('ruh', TF, 'روح المعاني', 'موضوع في كل حلقة: خلق آدم، والملائكة، والجن، وقصص القرآن وسوره.', arch('Ro7-Ma3ani_Mghamsi-mp3', 'روح المعاني', lambda f: not f['name'].startswith('61'), title=tail))
MQ = r'مع ?القرء?ان ?-? ?\d*'
prog('maa1', TF, 'مع القرآن 1', 'القرآن جزءًا جزءًا: كل حلقة مع جزء من الأجزاء الثلاثين.', arch('Ma3a-quran_Mghamsi-mp3', MQ, title=lambda t, k, f: f'الجزء {k}'))
prog('maa2', TF, 'مع القرآن 2', 'وقفات مع آيات من الفتح والقصص والكهف والصافات وغيرها.', arch('Ma3a-quran-2_Mghamsi-mp3', MQ))
prog('maa3', TF, 'مع القرآن 3', 'موضوعات في القرآن: السفر، واللباس، والإرث، والعدل، والقلم، والدواب.', arch('M3a-Quran-3_Saleh-Mghamsi-mp3', MQ))
prog('maa4', TF, 'مع القرآن 4', 'الحياة والموت، والعطاء والمنع، والزواج، والقرى، والزينة في القرآن.', arch('M3a-Quran-4_Saleh-Mghamsi-mp3', MQ))
prog('maa5', TF, 'مع القرآن 5', 'ثلاثون آية، كل واحدة عنوان حلقة.', arch('M3a-Quran-5_Saleh-Mghamsi-mp3', MQ))
prog('maa6', TF, 'مع القرآن 6', 'النبوة، والمهاجرون، والمرض، والحمية، والشجر، والفتنة في القرآن.', arch('Ma3a-Quran-6_Saleh-Mghamsi-mp3', MQ))
def V7(t):
    for a, b in {'اولم يكفهم انا انزلنا': 'أولم يكفهم أنا أنزلنا', 'اولم يكفهم انا أنزلنا': 'أولم يكفهم أنا أنزلنا', 'الكتاب1': 'الكتاب 1', 'احق هو قل اي وربي': 'أحق هو قل إي وربي', 'هل ادلكم على اهل قرية': 'هل أدلكم على أهل بيت', 'وقالوا ان نتبع': 'وقالوا إن نتبع', 'من ارضنا': 'من أرضنا', 'قل اتحاجوننا وهو': 'قل أتحاجوننا في الله وهو', 'أألد وانا': 'أألد وأنا', ' ؟': '؟'}.items(): t = t.replace(a, b)
    return t
prog('maa7', TF, 'مع القرآن 7', 'آية في كل حلقة: يكفلونه لكم، وماذا تفقدون، وأألد وأنا عجوز.', [ar(i, f, V7(t)) for i, f, t in shelf(27883, 27909)], '27 حلقة، وهي ما وجدناه من البرنامج بصيغة صوتية.')
MP = lambda pat: [(i[:-5], True) for i in sorted(os.listdir(C + '/ia')) if re.match(r'\d', i) and re.search(pat, n(json.load(open(f'{C}/ia/{i}'))['title']))]
def vid(pat, k):  # only as mp4: one item for each episode
    out = {}
    for i, _ in MP(pat):
        for f in files(i, '.mp4'): no = None if 'برومو' in IA[i]['title'] or 'دعاء' in IA[i]['title'] else num(n(IA[i]['title']).split(' ', 1)[1], k); no and out.setdefault(no, ar(i, f, re.sub(r'^\d+ *', '', tidy(re.sub(r'^\d+ *', '', n(IA[i]['title'])), k)), no))
    return [out[x] for x in sorted(out)]
prog('maa8', TF, 'مع القرآن 8', 'رمضان 1438: آيات مختارة، كل واحدة عنوان حلقة.', vid('مع القران 8|مع القرآن 8', MQ))
prog('maa11', TF, 'مع القرآن 11', 'رمضان 1440: الإفاضة، والزلزلة، ومنطق الطير وغيرها في القرآن.', vid('مع القرآن 11', MQ))
prog('azim', TF, 'تفسير القرآن العظيم', 'رمضان 1437: تفسير متصل للفاتحة وأول البقرة إلى الآية 74.', [ar(i, f, 'المقدمة') for i in ['alfirdaous.com_SalehAlMghamsi_TafseerAlQuoranAlAatheem'] for f in files(i, '.mp4')[:1]] + vid('تفسير القرآن العظيم', 'تفسير القران العظيم'))
prog('namariq', TF, 'ونمارق مصفوفة', 'مفردات وأعلام ومعانٍ من القرآن والسنة والأدب.', arch('islami-3033', 'ونمارق مصفو[فق]ه'))
prog('namariq2', TF, 'ونمارق مصفوفة 2', 'آيات من كل جزء، من الأول إلى الثلاثين.', yt('namariq2', [('aa_210_201607', True)], 'ونمارق مصفوفه ?2?'))
prog('fadail', TF, 'فضائل الآي', 'فضائل الآيات والسور، من الفاتحة إلى آخر المصحف.', arch('islami-521_202505', 'فضايل الاي', nums=False))
prog('bishara', TF, 'البشارة والنذارة في القرآن', 'آيات البشارة والنذارة وما فيها من وعد ووعيد.', arch('islami-515_202505', 'البشاره والنذاره في القران الكريم'))
prog('maalim', TF, 'معالم بيانية في آيات قرآنية', 'وقفات قصيرة مع بلاغة القرآن، نحو ثماني دقائق للحلقة.', arch('islami-523_202505'))
def durr():
    a = arch('islami-516_202505', 'الدر المنثور', lambda f: sec(f['length']) > 600, title=lambda t, k, f: re.sub(r'^\W*(وقفات )?(مع )?', '', re.sub(r'\[\d+\]', '', t)).replace(' –', ':'))
    f = next(f for f in files('Islamic_Tape-148_uP_bY_mUSLEm') if f['name'].startswith('098')); a.insert(1, ar('Islamic_Tape-148_uP_bY_mUSLEm', f, 'سورة البقرة', 2))
    for k, e in enumerate(a, 1): e['n'] = k
    return a
prog('durr', TF, 'الدر المنثور', 'وقفات مطولة مع سور القرآن: البقرة، ومريم، والزمر، والأنفال، ويوسف.', durr())
prog('taammulat', TF, 'تأملات قرآنية: البرنامج', 'تفسير آيات مختارة من البقرة إلى الروم.', yt('taammulat', [('Ta2amolat-Qura2anya_Saleh-Mghamsi-mp3', True)], 'تاملات قرانيه'))
prog('nayirat', TF, 'النيرات', 'مفردة قرآنية في كل حلقة: ضرب، وسجد، والكيد، والإرث.', arch('elnayeerat_Mghamsi-mp3', 'النيرات', nums=False))
prog('main', TF, 'من معين القرآن', 'مفاتيح الغيب، وبلاغة القرآن، وأصحاب الكهف، وسورة المسد.', arch('Men_Maiin_El_quran_uP_bY_mUSLEm', nums=False))
prog('muassal', TF, 'القول المؤصل في سور المفصل', 'تفسير سور المفصل في عشرين حلقة.', arch('9awl-Moassal_Saleh-Mghamsi-mp3', 'القول الموصل في سور المفصل', nums=False, title=lambda t, k, f: f'الحلقة {k}'))
prog('asrar', TF, 'أسرار التنزيل', 'آيات من ثلاث عشرة سورة، ربع ساعة للحلقة.', arch('islami-513_202505', 'اسرار التنزيل'))
prog('alam', TF, 'أعلام القرآن', 'قارون، ولقمان، وذو القرنين، والسامري، وأصحاب الأعراف.', yt('alam', [('a3lam-quran_Mghamsi-mp3', True)], 'اعلام القران', nums=False))
prog('alam-durus', TF, 'أعلام القرآن: الدروس', 'أربعة دروس مطولة في الأعلام المذكورين في القرآن.', arch('Islamic_Tape-148_uP_bY_mUSLEm', None, lambda f: '087' <= f['name'][:3] <= '090', nums=False))
prog('khazain', TF, 'خزائن الرحمة', 'خمس حلقات قصيرة مع آيات من القرآن.', yt('khazain', (), 'خزاين الرحمه'))

# ---- السيرة والتاريخ
prog('durra', SR, 'الدرة المضيئة في السيرة النبوية', 'شرح كتاب «الدرة المضيئة» في السيرة، ستة دروس كاملة.', arch('Islamic_Tape-148_uP_bY_mUSLEm', None, lambda f: '091' <= f['name'][:3] <= '096', nums=False))
KH = shelf(28090, 28119); assert len(KH) == 30
prog('khatam', SR, 'خاتم النبيين', 'السيرة النبوية في ثلاثين حلقة، من أم القرى إلى شمائله ﷺ.', yt('khatam', (), 'خاتم النبيين', sound=lambda x, no: near(KH[no - 1], x)))
prog('nadra', SR, 'نضرة النعيم', 'حياة النبي ﷺ وغزواته وأزواجه وعبادته، في 29 حلقة.', yt('nadra', [('Nadrat-Na3eem_Saleh-Mghamsi-mp3', True)], 'نضره النعيم'))
prog('anbiya', SR, 'معين الأنبياء', 'الوحي، والتفاضل بين الأنبياء، وقصصهم، وسنن الله فيهم.', yt('anbiya', [('Mu3een-alanbya_Mghamsi-mp3', True)], 'معين الانبياء', title=lambda t, no, x: re.sub(r'^عن ', '', t).replace('مخصصه للاسئلة', 'أسئلة')))
prog('baqi', SR, 'أهل البقيع', 'تراجم من دُفن في البقيع من الصحابة والتابعين والعلماء.', yt('baqi', [('ahel-ba9ee3_Mghamsi-mp3', True)], 'اهل البقيع', nums=False, rev=True) + videos({'44I75c1EjRI': 'سعد بن معاذ'}))
prog('mashariq', SR, 'مشارق الأنوار', 'أعلام من تاريخ الإسلام: القاسم بن سلام، والسيوطي، ويزيد بن الوليد.', yt('mashariq', (), 'مشارق الانوار'))
prog('faraid', SR, 'الفرائد المكية', 'تاريخ مكة وأهلها وبيت الله الحرام.', yt('faraid', (), 'الفرايد المكيه'))
prog('balad', SR, 'وهذا البلد الأمين', 'مكة من إبراهيم وإسماعيل إلى العهد النبوي.', yt('balad', [('aa_13_20160908', True)], 'وهذا البلد الامين'))

prog('haramain', SR, 'فضائل الحرمين', 'الروضة والمحراب والأسطوانات وأبواب المسجد النبوي، ومسجد قباء.', videos({'2xa1mi6iYUY': 'فضائل الروضة والمحراب في المسجد النبوي', 'nrCarprI9jQ': 'أسطوانات الروضة الشريفة', 'ijxX1tNh3rQ': 'بوابات المسجد النبوي', '96AnnQv_RRo': 'مسجد قباء 1', 'TKwbcbf80II': 'مسجد قباء 2'}))

# ---- العقيدة
prog('huwa', AQ, 'هو الله', 'أسماء الله الحسنى ومعانيها.', arch('Hoi-ALLAH_Mghamsi-mp3', 'هو الله', nums=False))
prog('dhikra', AQ, 'ذكرى', 'علم الله وقدرته وعزته وكلامه، ولذة النظر إلى وجهه الكريم.', yt('dhikra', [('Dikra_Mghamsi-mp3', True)], 'ذكري', nums=False, rev=True))
prog('uqba', AQ, 'عقبى الدار', 'نعيم أهل الجنة: مساكنها ولباسها وشرابها.', yt('uqba', [('3o9ba-dar_Mghamsi-video_201504', True)], 'عقبي الدار', nums=False, rev=True))
prog('ashrat', AQ, 'أشراط الساعة', 'أربعة دروس في علامات الساعة.', arch('Islamic_Tape-148_uP_bY_mUSLEm', None, lambda f: '083' <= f['name'][:3] <= '086', nums=False, title=lambda t, k, f: f'الدرس {k}'))

# ---- الحديث والفقه
prog('sadiq', FQ, 'الصادق المصدوق', 'حديث نبوي في كل حلقة وما فيه من أخبار الغيب.', yt('sadiq', [('elSade9-elmasdo9_Mghamsi-mp3', True)], 'الصادق المصدوق', nums=False))
prog('fiqh', FQ, 'تاريخ الفقه الإسلامي', 'نشأة الفقه من العهد النبوي إلى الأئمة الأربعة.', yt('fiqh', [('Tareekh-Feqh_Saleh-Mghamsi-mp3', True)], 'تاريخ الفقه الاسلامي'))
prog('hajj', FQ, 'الحج في القرآن', 'بناء البيت، والأذان بالحج، والأنساك، وأعمال يوم النحر.', yt('hajj', [('aa_16_201609', True)], 'الحج في القران'))
prog('hajj-ayat', FQ, 'آيات الحج في القرآن', 'دروس في آيات الحج، ثلث ساعة للدرس.', arch('islami-519_202505'))
prog('hajj-nabi', FQ, 'هكذا حج النبي ﷺ', 'حجة النبي ﷺ يومًا بيوم، من الميقات إلى طواف الوداع.', videos({'YhVrBH0Kr8g': 'الميقات', '8aN6bv7eDJ0': 'النبي ﷺ في مكة', 'OQNrwrhwKIk': 'يوم التروية', 'PiMOPE4gW-Y': 'يوم عرفة', 'tT8azkSrJ_g': 'أيام التشريق', 'GHrQT4RgXSE': 'طواف الوداع'}))
prog('aminan', FQ, 'ومن دخله كان آمنًا', 'المشاعر المقدسة: منى وعرفة ومزدلفة، ويوم النحر.', videos({'CWaOJRPr_Bw': 'مشعر منى', 'u_3z9K2aaS0': 'مشعر عرفة', 'UnkX6RRAoaw': 'مشعر مزدلفة', 'JD6hEOa5mp4': 'يوم النحر', 'BL-_EuFRPqw': 'أيام التشريق'}))
prog('arbaun', FQ, 'مختارات من الأربعين النووية', 'أربعة دروس في شرح أحاديث من الأربعين النووية.', videos({'LL9U5b8AF5k': 'الدرس الأول', 'GbC2UZJiJEY': 'الدرس الثاني', '0nDT4TThG1I': 'الدرس الثالث', 'ZlMWVaw7vJU': 'الدرس الرابع'}))
prog('zad', FQ, 'زاد الصائمين', 'كلمات قصيرة لكل يوم من رمضان.', yt('zad', [('aa_117_20160722', True), ('way_497', True)], 'زاد الصايمين'))

# ---- اللغة والأدب
prog('madaih', AD, 'المدائح النبوية', 'قصائد في مدح النبي ﷺ: كعب، وحسان، والبارودي، وشوقي.', arch('islami-3027', 'المدايح النبويه', nums=False))
prog('arjun', AD, 'العرجون القديم', 'النحو والبلاغة ومعاني القرآن، في حلقات تزيد على الساعة.', yt('arjun', [('El3arjon_Saleh-Mghamsi-mp3', True)], 'العرجون القديم'))

# ---- البرامج الجامعة
prog('maqam', JM, 'المقام الأمين', 'ساعة في التفسير والحديث واللغة وأخبار العرب، في 56 حلقة.', arch('elma9am-elameen_Mghamsi-mp3', 'المقام الامين', title=lambda t, k, f: tail(re.sub(r' ?حلقة \d+$', '', t), k, f)))
prog('baqiyat', JM, 'الباقيات الصالحات', 'أطول برامج الشيخ: القرآن والسنة والأدب والتاريخ.', yt('baqiyat', [('Ba9iyat-Salehat_Saleh-Mghamsi-mp3', True)], 'الباقيات الصالحات', 600, sect=lambda e: 'القسم ' + ['الأول', 'الثاني', 'الثالث', 'الرابع'][min(3, (e['n'] - 1) // 40)]), 'البرنامج في 161 حلقة، والحلقات 14 و15 و68 و77 و90 و137 لم نجد لها نسخة منشورة.')
prog('saihun', JM, 'السائحون', 'الروح، والعرش، والملائكة، والرسل، والرؤيا، وفتنة الدجال.', yt('saihun', [('elsae7on_Mghamsi-mp3', True)], 'السايحون', 1200))
prog('qutuf', JM, 'القطوف الدانية', 'محاضرات تزيد على الساعة في القرآن والسيرة والشعر والكتب.', more([e for e in yt('qutuf', [('el9otof-eldanya_Mghamsi-mp3', True), ('islami-3026', True)], 'القطوف الدانيه', 1200, nums=False) if e['t'] != 'الشعر الجاهلي'], 'islami-3026', '', {
     'الشعر الجاهل': 'الشعر الجاهلي', 'الجنة': 'الجنة', 'الانصاف': 'الإنصاف', 'التقديم والتاخير': 'التقديم والتأخير في كلام العليم الخبير', 'الدين المعاملة': 'الدين المعاملة', 'ايات السؤال': 'آيات السؤال في القرآن', 'المعاصرة': 'آيات في الأمة المعاصرة',
     'ثنائيات': 'ثنائيات في القرآن والسنة', 'رمضان بين': 'رمضان بين الفقه والإيمان', 'قبسات من القرءان': 'قبسات من القرآن والسنة', 'هدى الانبياء': 'من هدي الأنبياء'}))
prog('thamarat', JM, 'من كل الثمرات', 'قبس من السيرة، والقسم في القرآن، وحسن المقال، في 24 حلقة.', arch('islami-524_20250510', 'من كل الثمرات'))
prog('kalima', JM, 'الكلمة الطيبة', 'موضوع قصير في كل حلقة: الصدق مع الله، والرسل، وفوائد في التفسير.', yt('kalima', [('alkalema-tayebah', True)], 'الكلمه الطيبه', far=170))
prog('fasl', JM, 'فصل الخطاب', 'آية الكلالة، ومنازل الآخرة، والجساسة، وعدة الشهور.', yt('fasl', [('Fasl-khitab_Saleh-Mghamsi-mp3', True)], 'فصل الخطاب', 1000))
prog('lataif', JM, 'لطائف المعارف', 'ليلة القدر، وموسى والخضر، والمعلقات، وشوقي وحافظ.', more([e for e in yt('lataif', [('latta2f-elm3aref_Mghamsi-mp3', True)], 'لطايف المعارف', nums=False, rev=True) if e['t'] != 'إمام النحاة'], 'islami-3029', '', {
     'إمام النحاة': 'إمام النحاة', 'أصحاب الكهف': 'أصحاب الكهف', 'المسجد النبوي': 'المسجد النبوي', 'خصائص الأنبياء': 'خصائص الأنبياء', 'الجبال': 'ويسألونك عن الجبال', 'آية الكرسي': 'آية الكرسي', 'الأدب المعاصر': 'الأدب المعاصر', 'عيسى': 'عيسى عليه السلام'}))
prog('nur', JM, 'نور على نور', 'غزوة أحد، ورؤيا الملك، وأصحاب الحجر، وسور من القرآن.', arch('islami-3031'))
prog('dhawata', JM, 'ذواتا أفنان', 'سور وأيام وأعلام: يوم بدر، وأبو تمام، وصلح الحديبية.', arch('Islamic_Tape-221_uP_bY_mUSLEm', nums=False))
DS = r'دار ?السلام ?[1-6]?'
prog('salam1', JM, 'دار السلام 1', 'رمضان 1434: السحور، والشفاعة، وفتح مكة، وأولياء الله.', yt('salam1', [('Dar-Salam-1_Saleh-Mghamsi-mp3', True)], DS))
prog('salam2', JM, 'دار السلام 2', 'رمضان 1435: مدن وأماكن وأيام، من الأقصى إلى عمورية.', yt('salam2', [('Dar-Salam-2_Saleh-Mghamsi-mp3', True)], DS))
prog('salam3', JM, 'دار السلام 3', 'رمضان 1436: تفسير جزء عمّ سورةً سورة.', [ar(i, f, t.replace('الهممزة', 'الهمزة').replace('الإنفطار', 'الانفطار').replace('الإنشقاق', 'الانشقاق').replace('الاعلى', 'الأعلى') if 'سور' in t else 'سورة ' + t) for i, f, t in shelf(31048, 31074)])
prog('salam4', JM, 'دار السلام 4', 'رمضان 1437: آداب وأحكام ومواقف من التاريخ والأدب.', yt('salam4', (), DS))
prog('salam5', JM, 'دار السلام 5', 'رمضان 1438: تفسير سورة آل عمران، وشرح أحاديث، ثم العشرة المبشرون بالجنة.', yt('salam5', (), DS))
prog('salam6', JM, 'دار السلام 6', 'رمضان 1439: وقفات مع آيات من الأجزاء الثلاثين، ثم مع أحاديث الأحكام.', yt('salam6', (), DS))
