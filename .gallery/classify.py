import re
RULES=[
 ("medical","عياد|صيدلي|pharmacy|dental|اسنان|أسنان|طبيب|doctor|مستشف|hospital|معمل|تحليل|عيون|نظار|optic|physio|علاج طبيعي|بيطر|vet|تغذي|nutrition|تأمين طبي|claims|icu|patient|clinic|صح|طبي|medical|صحه"),
 ("law","محام|law|قانون|عدل|شرعي|legal|استشار"),
 ("food","مطعم|restaurant|كافي|cafe|coffee|بيتزا|pizza|بيكري|bakery|مخبز|مطبخ|kitchen|طبق|tabaq|برجر|burger|مأكولات|food|اكل|أكل|حلويات|dessert|مشوي|grill"),
 ("beauty","حلاق|barber|صالون|salon|بيوتي|beauty|سبا|spa|مكياج|makeup|اظافر|أظافر|nails|بشرة|skincare|حلاقة"),
 ("education","مدرس|تعليم|كورس|academy|اكاديمي|أكاديم|معهد|institute|elearning|دروس|سنتر|tutor|مدرسة|school|جامع|تعلم|طالب|امتحان|quiz"),
 ("fitness","جيم|gym|فيتنس|fitness|كوتش|coach|رياض|بادل|padel|تمارين|workout|لياقة"),
 ("logistics","لوجست|logistics|شحن|شيب|shipping|توصيل|delivery|اسطول|أسطول|fleet|نقل|moving|dispatch|express|ems|مخزن|warehouse|تخليص|quickcommerce"),
 ("travel","سفر|travel|فندق|hotel|نزل|رحل|tourism|سياح|flight|طيران|حجوزات"),
 ("realestate","عقار|عقارات|real estate|شقق|شقة|فيلا|property|سكن|ايجار|إيجار|ديكور|interior|اثاث|أثاث|furniture"),
 ("retail","متجر|store|shop|بوتيك|boutique|تجار|retail|ecommerce|ماركت|سوبر|grocery|بقال|ملابس|ازياء|أزياء|fashion|عطور|perfume|اكسسوار|إلكترون|اجهزة|أجهزة|هدايا"),
 ("services","ورشة|صيان|garage|car |سيار|محطة|وقود|fuel|مساحة عمل|cowork|تصوير|photo|studio|استوديو|تنظيف|cleaning|صحة منزلية|laundry|مغسلة"),
 ("saas","os|منصة|platform|نظام|system|dashboard|لوح|saas|crm|erp|bi |analytics|ai |automation|presentation|عرض تقديمي|pos|كاشير|فاتور|invoice|محاسب|content|محتوى|brand|هوية|cms|booking"),
 ("apps","تطبيق|app|مهام|todo|قران|قرآن|اذكار|أذكار|دعاء|مواقيت|زفاف|دعوة|cv|سيرة|لعبة|game|موسيق|نغم"),
]
def classify(text):
    t=text.lower()
    for cid,pat in RULES:
        if re.search(pat,t): return cid
    return "apps"
def short_desc(meta_desc,h1,title,name):
    s=(meta_desc or '').strip()
    if not s: s=(h1 or title or name).strip()
    s=re.sub(r'\s+',' ',s)
    # first sentence
    m=re.match(r'(.{10,110}?)[.،؛]',s)
    if m: s=m.group(1)
    if len(s)>105:
        cut=s[:105]
        cut=cut[:cut.rfind(' ')] if ' ' in cut else cut
        s=cut.rstrip('،, ')
    return s.strip()
