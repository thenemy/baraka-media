import os, zipfile
from PIL import Image, ImageDraw
from render import F, tw, CREAM, GREEN, GREEN_D, GOLD, INK
import posts as P
import char

W, H = 1080, 1920
OUT = '/mnt/user-data/outputs/stories_konveyer'
GRAY = (110, 120, 114); WHITE = (255, 255, 255)

def bg(dark):
    base = GREEN if dark else CREAM
    g1 = (31, 86, 66) if dark else (228, 221, 203); g2 = (38, 98, 76) if dark else (214, 205, 184)
    im = Image.new('RGB', (W, H), base); d = ImageDraw.Draw(im)
    for x in range(0, W, 54): d.line([(x, 0), (x, H)], fill=g1 if x % 270 else g2, width=2)
    for y in range(0, H, 54): d.line([(0, y), (W, y)], fill=g1 if y % 270 else g2, width=2)
    return im.convert('RGBA')

def top(im, tag, dark):
    P.pill(im, 70, 150, 'BARAKA EDU', GOLD if dark else GREEN, GREEN_D if dark else CREAM, sz=28, h=58)
    P.pill(im, 70, 228, tag, (38, 98, 76) if dark else (232, 224, 204), CREAM if dark else INK, sz=28, h=58)

def dashed(d, box, col, dash=26, gap=16, w=4):
    x0, y0, x1, y1 = box
    for x in range(x0, x1, dash + gap):
        d.line([(x, y0), (min(x + dash, x1), y0)], fill=col, width=w); d.line([(x, y1), (min(x + dash, x1), y1)], fill=col, width=w)
    for y in range(y0, y1, dash + gap):
        d.line([(x0, y), (x0, min(y + dash, y1))], fill=col, width=w); d.line([(x1, y), (x1, min(y + dash, y1))], fill=col, width=w)

def char_at(im, pose, x, y, h):
    c = char.draw(pose); s = h / c.height
    im.alpha_composite(c.resize((int(c.width * s), int(h)), Image.LANCZOS), (int(x), int(y)))

def s_poll(q, pose):
    im = bg(True); d = ImageDraw.Draw(im); top(im, 'SAVOL', True)
    y = P.text_block(d, 70, 380, q, 84, CREAM, maxw=940, lh=1.1)
    dashed(d, (110, y + 70, 970, y + 390), (120, 170, 145))
    char_at(im, pose, W - 520, H - 860, 760)
    return im

def s_fact(title, body, pose):
    im = bg(False); d = ImageDraw.Draw(im); top(im, 'BILASIZMI?', False)
    P.card(im, (70, 380, 1010, 1080))
    d = ImageDraw.Draw(im)
    y = P.text_block(d, 120, 440, title, 66, GREEN, maxw=840, lh=1.12)
    P.text_block(d, 120, y + 30, body, 46, INK, wg=500, maxw=840, lh=1.25)
    char_at(im, pose, W - 500, H - 780, 700)
    return im

def s_anons(n, title, pose):
    im = bg(True); d = ImageDraw.Draw(im); top(im, 'YANGI VIDEO', True)
    d.text((70, 420), f'#{n:02d}', font=F(64, 700), fill=GOLD, anchor='la')
    y = P.text_block(d, 70, 510, title, 92, CREAM, maxw=940, lh=1.08)
    P.text_block(d, 70, y + 30, 'Hoziroq ko\'ring — havola pastda', 44, (200, 215, 205), wg=600, maxw=900)
    dashed(d, (300, 1560, 780, 1700), GOLD)
    char_at(im, pose, 60, H - 980, 640)
    return im

CTAS = [('Uydan turib buxgalteriyani o\'rganmoqchimisiz?', 'Direct\'ga «+» yozing — bepul darsga taklif qilamiz'),
        ('Buxgalter bo\'lish uchun tajriba shart emas', 'Noldan o\'rgatamiz. Direct\'ga «+» yozing — bepul dars'),
        ('Bepul dars: buxgalteriya noldan', 'Joy cheklangan. Direct\'ga «+» yozing'),
        ('Savolingiz bormi?', 'Pastga yozing — eng qiziqlariga videoda javob beramiz')]

def s_cta(i):
    main, sub = CTAS[i % len(CTAS)]
    im = bg(True); d = ImageDraw.Draw(im); top(im, 'BEPUL DARS' if i % 4 != 3 else 'SAVOL-JAVOB', True)
    y = P.text_block(d, 70, 400, main, 88, CREAM, maxw=940, lh=1.1)
    d.rounded_rectangle([70, y + 60, 1010, y + 330], 44, fill=GOLD)
    d.ellipse([110, y + 125, 260, y + 275], fill=GREEN_D)
    d.line([(185, y + 160), (185, y + 240)], fill=GOLD, width=18); d.line([(145, y + 200), (225, y + 200)], fill=GOLD, width=18)
    P.text_block(d, 300, y + 120, sub, 44, GREEN_D, wg=700, maxw=670, lh=1.15)
    if i % 4 == 3: dashed(d, (110, y + 420, 970, y + 760), (120, 170, 145))
    else: char_at(im, 'cool', W - 470, H - 760, 680)
    d.text((70, H - 130), 'barakaeducation.uz', font=F(36, 600), fill=(200, 215, 205), anchor='lm')
    return im

DAYS = [
 (1, 'Xususiy maktab puli — soliqsiz?', 'Farzandingiz xususiy bog\'cha yoki maktabga boradimi?', ('Ha', 'Yo\'q'),
  'Oylikdan to\'lanadigan ba\'zi xarajatlar soliqdan ozod', 'Masalan, farzandning o\'qishi. Qanday qilib — bugungi videoda.'),
 (2, 'Xodimni YaTT qilish — soliqni tejaydimi?', 'Xodimni YaTT qilsangiz — soliq tejaladi. MIF yoki HAQIQAT?', ('MIF', 'HAQIQAT'),
  'Tekshiruvda birinchi savol', 'Kim aslida xodim, kim hamkor? Javobi — bugungi videoda.'),
 (3, 'Uydan turib buxgalter bo\'lish mumkinmi?', 'Uydan turib ishlashni xohlaysizmi?', ('Ha, albatta', 'Hozircha yo\'q'),
  'Buxgalterning ishi deyarli to\'liq onlayn', 'Hisobot, faktura, bank — hammasi kompyuterda.'),
 (4, '10 soniyada: 8 mln — qo\'lga qancha?', 'Maosh 8 000 000 so\'m. Qo\'lga qancha tegadi?', ('7 040 000', '7 200 000'),
  'Kvizda qatnashing!', 'To\'g\'ri javob va hisob-kitob — bugungi videoda.'),
 (5, 'Korporativ karta: chek yo\'q — soliq bor', 'Korporativ kartadan xarid qilganda chekni saqlaysizmi?', ('Doim', 'Ba\'zan'),
  'Hujjatsiz xarajat', 'Soliq tekshiruvida tan olinmaydi. Nima qilish kerak — bugungi videoda.'),
 (6, 'Tekin tushlik — aslida tekinmi?', 'Ishxonangizda tushlik tekinmi?', ('Ha', 'Yo\'q'),
  'Tekin tushlik ham daromad?', 'Ha, soliq nuqtai nazaridan. Batafsil — bugungi videoda.'),
 (7, 'Do\'kon · 3-qism: narx +3%', 'Narxni 3% oshirsangiz, foyda qancha o\'sadi?', ('3% ga', '2 baravar'),
  'Eslatma: 2-qism', '50 mln oborotdan egasiga atigi 1 216 000 qolgan edi. Bugun — davomi.'),
 (0, 'Umumiy: non narxi', '2018-yilda bir buxanka non qancha turardi?', ('650 so\'m', '1 200 so\'m'),
  'Narxni so\'mda emas — ish vaqtida o\'lchang', '2018-yilda ham, hozir ham bitta non ≈ 4 daqiqalik ish. O\'rtacha oylik bilan hisoblaganda.'),
 (0, 'Umumiy: bank omonati', 'Bankdagi omonatingiz foiziga soliq to\'laysizmi?', ('Ha, 12%', 'Yo\'q'),
  'Omonat foizi — soliqdan ozod', 'Oylikdan 12%, dividenddan 5% soliq olinadi. Bank omonati foizi esa 1998-yildan beri soliqsiz.'),
 (0, 'Umumiy: bonus', 'Ishxonadan bonus oldingiz. Undan soliq olinadimi?', ('Ha', 'Yo\'q, bonus — sovg\'a'),
  'Bonus — bu ham oylik', 'Mukofot, bonus, 13-oylik — hammasidan 12% daromad solig\'i olinadi. Qo\'lga kelishidan oldin hisoblang.'),
 (8, 'IT Park: biriga +4 mln', 'Bir xil oylik. IT Park kompaniyasida qo\'lga ko\'proq tegadimi?', ('Ha', 'Yo\'q, bir xil'),
  'IT Parkda daromad solig\'i — 7,5%', 'Oddiy kompaniyada 12%. 8 mln oylikda farq — yiliga 4 320 000 so\'m.'),
 (0, 'Umumiy: soliq tarixi', 'Soliqni birinchi bo\'lib kim o\'ylab topgan deb o\'ylaysiz?', ('Qadimgi Misr', 'Rim imperiyasi'),
  'Soliq — 5 000 yillik tarix', 'Qadimgi Misrda dehqonlar hosilning bir qismini davlatga berishgan. Soliq — eng qadimgi qoidalardan biri.'),
 (0, 'Kviz: bonus 2 mln', 'Bonus — 2 000 000 so\'m. Qo\'lingizga qancha tegadi?', ('2 000 000', '1 760 000'),
  'To\'g\'ri javob — 1 760 000', 'Bonusdan ham 12% daromad solig\'i olinadi: 2 000 000 − 240 000 = 1 760 000 so\'m.'),
]
POSES = ['think', 'idea', 'shock', 'neutral']

def build():
    os.makedirs(OUT, exist_ok=True); allp = []
    for k, (n, title, q, opts, ft, fb) in enumerate(DAYS):
        dd = f'{OUT}/kun{k+1:02d}_video{n:02d}'; os.makedirs(dd, exist_ok=True)
        S = [s_poll(q, POSES[k % 4]), s_fact(ft, fb, 'idea'), s_anons(n, title, 'neutral'), s_cta(k)]
        names = ['1_10-00_savol.jpg', '2_13-00_fakt.jpg', '3_19-00_yangi_video.jpg', '4_21-00_bepul_dars.jpg']
        for s, nm in zip(S, names):
            p = f'{dd}/{nm}'; s.convert('RGB').save(p, quality=92); allp.append(p)
        stk = 'Вопрос (стикер)' if k % 4 == 3 else 'Ничего, текст уже на картинке'
        with open(f'{dd}/qanday_joylash.txt', 'w') as f:
            f.write(f'День {k+1} · видео #{n:02d} «{title}»\n\n'
                    f'1) 10:00 savol — стикер «Опрос» на пунктирную рамку: {opts[0]} / {opts[1]}\n'
                    f'2) 13:00 fakt — без стикеров\n'
                    f'3) 19:00 yangi video — сразу после выхода рилса: стикер «Ссылка» на рилс в золотую рамку (или «поделиться рилсом в сторис»)\n'
                    f'4) 21:00 bepul dars — {stk}\n')
    z = f'{OUT}.zip'
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zz:
        for root, _, fs in os.walk(OUT):
            for f in fs: zz.write(os.path.join(root, f), os.path.relpath(os.path.join(root, f), os.path.dirname(OUT)))
    return allp, z

if __name__ == '__main__':
    a, z = build(); print(len(a), z)

# ---- API variants (no stickers): answers go to DM ----
def s_poll_api(q, opts, pose):
    im = bg(True); d = ImageDraw.Draw(im); top(im, 'SAVOL', True)
    y = P.text_block(d, 70, 380, q, 84, CREAM, maxw=940, lh=1.1)
    for k, o in enumerate(opts):
        yy = y + 70 + k * 170
        d.rounded_rectangle([70, yy, 1010, yy + 140], 36, fill=(38, 110, 82))
        d.text((120, yy + 70), f"{'AB'[k]})  {o}", font=F(56, 700), fill=CREAM, anchor='lm')
    d.text((70, y + 70 + len(opts) * 170 + 40), 'Javobni Direct\'ga yozing ↓', font=F(40, 700), fill=GOLD, anchor='la')
    char_at(im, pose, W - 520, H - 860, 760)
    return im

def s_cta_api(i):
    main, sub = CTAS[i % 3]
    im = bg(True); d = ImageDraw.Draw(im); top(im, 'BEPUL DARS', True)
    y = P.text_block(d, 70, 400, main, 88, CREAM, maxw=940, lh=1.1)
    d.rounded_rectangle([70, y + 60, 1010, y + 330], 44, fill=GOLD)
    d.ellipse([110, y + 125, 260, y + 275], fill=GREEN_D)
    d.line([(185, y + 160), (185, y + 240)], fill=GOLD, width=18); d.line([(145, y + 200), (225, y + 200)], fill=GOLD, width=18)
    P.text_block(d, 300, y + 120, sub, 44, GREEN_D, wg=700, maxw=670, lh=1.15)
    char_at(im, 'cool', W - 470, H - 760, 680)
    d.text((70, H - 130), 'barakaeducation.uz', font=F(36, 600), fill=(200, 215, 205), anchor='lm')
    return im

def build_api(day_idx, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    n, title, q, opts, ft, fb = DAYS[day_idx]
    poses = ['think', 'idea', 'idea', 'cool']
    s_poll_api(q, opts, poses[day_idx % 2]).convert('RGB').save(f'{out_dir}/1_savol.jpg', quality=92)
    s_fact(ft, fb, 'idea').convert('RGB').save(f'{out_dir}/2_fakt.jpg', quality=92)
    s_cta_api(day_idx).convert('RGB').save(f'{out_dir}/4_bepul_dars.jpg', quality=92)

DAYS.append((0, "Tarix: Al Capone", "Al Capone'ni oxiri nima uchun qamashgan?", ('Qotillik uchun', "Soliq uchun"), "To'g'ri javob — soliq", "1931-yil sud uni soliqdan qochgani uchun 11 yilga qamadi va 50 000 dollar jarima soldi. Manba: AQSh Milliy arxivi."))
DAYS.append((0, "Nasiya yoki kredit", "Nasiya narxi naqd narxdan qimmat. Bu nima?", ('Nasiya', 'Kredit'), "To'g'ri javob — kredit", "Haqiqiy nasiyada narx bir xil, ustama, foiz va penya yo'q. Narx qimmat bo'lsa — bu boshqa nomdagi kredit."))
DAYS.append((0, "Do'kon: uyga olib ketish", "Do'konchi oyiga 500 ming so'mlik tovarni uyiga olib ketsa, qo'liga qancha qoladi?", ('1 216 000', '741 000'), "To'g'ri javob — 741 000", "Savdo 50 mln, foyda 1 216 000 edi. Yozilmagan 500 000 so'mlik tovar foydaning qariyb 40% ini yeydi. Yechim — har bir olgan narsangizni yozing."))
DAYS.append((0, "Do'kon: qarz daftari", "Daftarda 30 kishi, har birida 100 ming qarz. Jami qancha?", ('300 ming', '3 million'), "To'g'ri javob — 3 million", "Foyda oyiga 1,2 mln bo'lsa, bu — 2,5 oylik foyda. Pul kassada emas, daftarda turibdi. Qarzga chegara qo'ying va har oy hisob-kitob qiling."))
DAYS.append((0, "Do'kon: muddati o'tgan tovar", "Oyiga 36 mln lik tovarning 1% i muddati o'tib ketsa — qancha yo'qotasiz?", ('36 ming', '360 ming'), "To'g'ri javob — 360 ming", "Sut, non, kolbasa — 1% ham sezilmaydi, lekin oyiga 360 ming, yiliga 4,3 mln so'm. Yechim: muddati yaqinlarini oldinga qo'ying va kamroq, tez-tez buyurtma bering."))
DAYS.append((0, "Do'kon: hammasi birga", "Do'konchi qo'limga 1,2 mln qoladi deb o'ylaydi. Uyga olish va muddati o'tgan tovardan keyin aslida qancha?", ('1,2 mln', '400 ming'), "To'g'ri javob — taxminan 400 ming", "Uyga olib ketish — 500 ming, muddati o'tgan tovar — 360 ming. Har oy 860 ming sezilmay ketadi. Ustiga 3 mln daftarda turibdi. Yechim — har bir operatsiyani yozish."))
DAYS.append((0, "Bitta kofe", "Har ish kuni 25 ming so'mlik bitta kofe. Bir yilda qancha bo'ladi?", ('3 mln', '6,6 mln'), "To'g'ri javob — 6,6 mln", "25 000 × 22 ish kuni = 550 ming oyiga, yiliga 6,6 mln so'm — deyarli bir oylik o'rtacha maosh. Kofeni tashlamang, shunchaki hisoblang."))
DAYS.append((0, "Tekin tushlik", "Ishxona har kuni tekin tushlik beradi. Bundan soliq olinadimi?", ("Yo'q, tekin-ku", 'Ha, 12%'), "To'g'ri javob — ha, 12%", "Xodimga beriladigan ovqat ham daromad hisoblanadi: 12% daromad solig'i. Oyiga 1 mln lik ovqat = 120 ming soliq. Tekin tushlik ham — oylikning bir qismi."))
DAYS.append((0, "Penya", "Soliqni kechiktirsangiz, har bir kun uchun penya qancha?", ("Summaning 1%", "MB stavkasining 1/300"), "To'g'ri javob — 1/300", "Penya — Markaziy bank stavkasining 1/300 qismi, har kun uchun (Soliq kodeksi, 110-modda). 10 mln qarzga bir yilda ≈ 1,7 mln penya yig'iladi. Eng arzoni — o'z vaqtida to'lash."))
DAYS.append((0, "Dividend", "Firma egasi foydani dividend qilib olsa — qancha soliq to'laydi?", ('12%', '5%'), "To'g'ri javob — 5%", "Oylikdan daromad solig'i — 12%, dividenddan — 5%. Lekin dividend faqat soliqlar to'langandan keyingi sof foydadan beriladi. Shuning uchun egasi uchun ikkalasi ham kerak."))
DAYS.append((0, "Jarima BHM", "Soliq jarimasi «15–25 BHM» deb yozilgan. So'mda bu qancha?", ('600 ming atrofida', '6,6–11 mln'), "To'g'ri javob — 6,6–11 mln", "1-sentabrdan 1 BHM (bazaviy hisoblash miqdori) = 440 000 so'm. 15 BHM = 6,6 mln, 25 BHM = 11 mln. Jarima «kichik raqam» bo'lib ko'rinadi — aslida oylikdan ham ko'p."))
DAYS.append((0, "Bojxona 2027", "1-yanvardan chet eldan limitdan ortiq narsa olib kelsangiz — qancha to'laysiz?", ('30%', '20%'), "To'g'ri javob — 20%", "Jismoniy shaxslar uchun yagona bojxona to'lovi 30% dan 20% ga tushadi (kamida 2 $/kg). Samolyotda bojsiz limit — 1 000 $. Farmon UP-174, 27.08.2026."))
DAYS.append((0, "Nasiya 2027", "1-yanvardan nasiya muddati ko'pi bilan qancha bo'ladi?", ('12 oy', '24 oy'), "To'g'ri javob — 12 oy", "Yangi qoidalar (PQ-294): muddat 12 oygacha, summa 250 BHM gacha (≈110 mln), ustama alohida yoziladi, muddatidan oldin to'lasangiz — jarimasiz."))
DAYS.append((0, "KATM xabarnoma", "Sizning nomingizga kimdir kredit olsa — qanday bilib qolasiz?", ("Bank qo'ng'iroq qiladi", 'KATM SMS yuboradi'), "To'g'ri javob — KATM SMS", "Markaziy bank tashabbusi bilan KATM «Kredit-xabarnoma» xizmatini ishga tushirdi: nomingizga kredit rasmiylashtirilsa, darhol SMS yoki push-xabar keladi. Ulanib qo'ying."))
DAYS.append((0, "O'rtacha oylik 2026", "O'zbekistonda o'rtacha oylik qancha deb o'ylaysiz?", ('5,2 mln', '7,3 mln'), "To'g'ri javob — 7,3 mln", "Statistika: 2026-yil yanvar–sentabrda o'rtacha nominal oylik — 7 274 000 so'm. 12% soliqdan keyin qo'lga taxminan 6,4 mln tegadi."))
DAYS.append((0, "Ijtimoiy soliq", "Oyligingizdan 12% ijtimoiy soliqni kim toʻlaydi?", ('Men', 'Ish beruvchi'), "Toʻgʻri javob — ish beruvchi", "Ijtimoiy soliq (12%) ish beruvchi hisobidan toʻlanadi va oyligingizdan ushlanmaydi. Sizdan faqat daromad soligʻi — 12% ushlanadi."))
DAYS.append((0, "Shaxmat va pul", "Jahon chempionatida bitta gʻalaba qancha turadi?", ('20 000 $', '200 000 $'), "Toʻgʻri javob — 200 000 $", "FIDE qoidasi: jahon chempionati oʻyinida har bir gʻalaba uchun 200 ming dollar. Javohir Sindarov 5-partiyada yutdi — hisob 3:2."))
DAYS.append((0, "INPS 0,1%", "Oyligingizdan shaxsiy pensiya hisobingizga qancha oʻtadi?", ('1%', '0,1%'), "Toʻgʻri javob — 0,1%", "Daromad soligʻining (12%) 0,1% qismi INPS — shaxsiy pensiya hisobingizga tushadi. 8 mln oylikdan bu oyiga 8 ming soʻm."))
DAYS.append((0, 'Yillik taʼtil', 'Qonun boʻyicha yillik taʼtil kamida necha kun?', ('14 kun', '21 kun'), 'Toʻgʻri javob — 21 kun', 'Mehnat kodeksi: yillik asosiy taʼtil — kamida 21 kalendar kun. Ish beruvchi kamroq bera olmaydi. Ishdan ketsangiz, olinmagan taʼtil uchun pul toʻlanadi.'))
DAYS.append((0, "Ortiqcha ish soati", "Ish vaqtidan tashqari ishlasangiz — qancha toʻlanishi kerak?", ("1,5 baravar", "kamida 2 baravar"), "Toʻgʻri javob — kamida 2 baravar", "Mehnat kodeksi: ish vaqtidan tashqari, dam olish va bayram kunlaridagi ish uchun kamida ikki hissa haq toʻlanadi (gov.uz)."))
DAYS.append((0, "Sinov muddati", "Ishga kirganda sinov muddati koʻpi bilan qancha boʻlishi mumkin?", ("6 oy", "3 oy"), "Toʻgʻri javob — 3 oy", "Mehnat kodeksi: dastlabki sinov 3 oydan oshmaydi. Homilador ayollar va oʻqishni 3 yil ichida bitirib, ilk bor ishga kirganlarga sinov qoʻyilmaydi (gov.uz)."))
DAYS.append((0, "Tungi smena", "Soat 22:00 dan keyin ishlasangiz — har bir soat qancha toʻlanishi kerak?", ("Oddiy soatdek", "kamida 1,5 baravar"), "Toʻgʻri javob — kamida 1,5 baravar", "Mehnat kodeksi: soat 22:00 dan 06:00 gacha — tungi vaqt. Bu soatlardagi ish uchun haq kamida bir yarim baravar toʻlanadi. Hisob varaqangizni tekshiring (uza.uz)."))
DAYS.append((0, "Ishdan boʻshatish oldidan", "Shtat qisqarib, ishdan boʻshatilyapsiz. Yangi ish izlashga pullik kun beriladimi?", ("Yoʻq", "Ha, haftada 1 kun"), "Toʻgʻri javob — haftada kamida 1 kun", "Mehnat kodeksi: shtat qisqarsa, kamida 2 oy oldin yozma ogohlantiriladi. Shu davrda yangi ish izlash uchun haftada kamida 1 kun beriladi, oylik saqlanadi (yuz.uz)."))
DAYS.append((0, "Ishdan boʻshatish nafaqasi", "12 yil ishladingiz, shtat qisqardi. Nafaqa kamida qancha?", ("Yarim oylik", "1,5 oylik"), "Toʻgʻri javob — 1,5 oylik", "Mehnat kodeksi: nafaqa stajga bogʻliq — 3 yilgacha 50%, 5–10 yil 100%, 10–15 yil 150%, 15 yildan koʻp kamida 200% oʻrtacha oylik (gov.uz)."))
DAYS.append((0, "Kasallik varaqasi", "Stajingiz 5 yil, kasal boʻldingiz. Kasallik varaqasi oyligingizning qanchasini qoplaydi?", ("100%", "60%"), "Toʻgʻri javob — 60%", "1-iyul 2026 dan: 6 oydan 8 yilgacha staj — 60%, 8 yildan koʻp — 80% oʻrtacha oylik. Dastlabki 5 kunni ish beruvchi, keyingisini Ijtimoiy sugʻurta jamgʻarmasi toʻlaydi (kursiv.uz)."))
DAYS.append((0, "Tugʻruq taʼtili", "Homiladorlik va tugʻish taʼtili necha kun?", ("70 kun", "126 kun"), "Toʻgʻri javob — 126 kun", "Jami 126 kalendar kun, murakkab tugʻruq yoki egizakda — 140 kun. Nafaqa sugʻurta stajiga bogʻliq: 10–24 oy — 75%, 25–60 oy — 85%, 5 yildan koʻp — 100% oʻrtacha oylik (kun.uz)."))
DAYS.append((0, "Eng kam oylik", "1-sentabrdan qonun boʻyicha eng kam oylik qancha?", ("1,27 mln", "1,36 mln"), "Toʻgʻri javob — 1,36 mln", "1-sentabr 2026 dan eng kam oylik (MHTEKM) — 1,36 mln soʻm, oldin 1,27 mln edi. Toʻliq stavkada ishlasangiz, oylik bundan kam boʻla olmaydi (buxgalter.uz)."))
DAYS.append((0, "Oylik necha marta", "Qonun boʻyicha oylik oyiga kamida necha marta toʻlanishi kerak?", ("1 marta", "2 marta"), "Toʻgʻri javob — kamida 2 marta", "Mehnat kodeksi: ish haqi har yarim oyda kamida bir marta toʻlanadi, toʻlovlar orasi 16 kundan oshmaydi. Toʻlov kuni dam olishga toʻgʻri kelsa — bir kun oldin beriladi (gov.uz)."))
DAYS.append((0, "Oʻz xohishi bilan ketish", "Oʻz xohishingiz bilan ishdan ketyapsiz. Necha kun oldin ogohlantirasiz?", ("1 oy", "14 kun"), "Toʻgʻri javob — 14 kun", "Mehnat kodeksi 160-modda: ish beruvchini 14 kalendar kun oldin yozma ogohlantirasiz. Kelishsangiz — ertaroq ketish mumkin, arizani oxirgi kungacha qaytarib olsa ham boʻladi (uza.uz)."))
DAYS.append((0, "Bayram kuni ishlash", "1-yanvar kuni ishga chiqsangiz — qancha toʻlanishi kerak?", ("Oddiy kundek", "kamida 2 baravar"), "Toʻgʻri javob — kamida 2 baravar", "Mehnat kodeksi: dam olish va bayram kunidagi ish uchun kamida 2 baravar haq toʻlanadi. Xodim xohlasa — oddiy haq va boshqa dam olish kuni oladi (gov.uz, daryo.uz)."))
DAYS.append((0, "Uy soligʻi muddati", "Uyingiz uchun mol-mulk soligʻini qachongacha toʻlaysiz?", ("1-dekabrgacha", "15-aprel va 15-oktabr"), "Toʻgʻri javob — 15-aprel va 15-oktabr", "Soliq kodeksi, 440-modda: jismoniy shaxslar mol-mulk soligʻini ikki teng qismda — 15-aprel va 15-oktabrgacha toʻlaydi. Xabarnoma 1-martgacha SMS va shaxsiy kabinetga keladi (gov.uz)."))
DAYS.append((0, "Yangi yil dam olish", "Besh kunlik ish haftasida Yangi yilda ketma-ket necha kun dam olamiz?", ("3 kun", "4 kun"), "Toʻgʻri javob — 4 kun", "31-dekabr (12-dekabrdan koʻchirilgan) + 1-yanvar bayram + 2–3-yanvar dam olish. Ishga 4-yanvar, dushanba chiqiladi. Olti kunlik haftada — 3 kun (uza.uz, kun.uz)."))
DAYS.append((0, "Oylik kechiksa", "Oylik 10 kun kechikdi. Ish beruvchi ustiga kompensatsiya toʻlashi shartmi?", ("Yoʻq, aybi boʻlmasa", "Ha, har bir kun uchun"), "Toʻgʻri javob — ha, har bir kun uchun", "Mehnat kodeksi 333-modda: kechikkan har bir kun uchun Markaziy bank stavkasining 10% i miqdorida kompensatsiya toʻlanadi — ish beruvchining aybi bor-yoʻqligidan qatʼi nazar (buxgalter.uz)."))
DAYS.append((0, "Ijara soligʻi", "Kvartirangizni ijaraga berdingiz. Ijara pulidan soliq toʻlaysizmi?", ("Yoʻq, bu shaxsiy pul", "Ha, 12%"), "Toʻgʻri javob — ha, 12%", "Ijara daromadidan 12% daromad soligʻi toʻlanadi. Toshkentda 2026-yil uchun eng kam ijara — oyiga 1 m² ga 30 ming soʻm: shartnomada kamroq yozilsa ham soliq shundan hisoblanadi (buxgalter.uz, spot.uz)."))
DAYS.append((0, "Kontrakt va soliq", "Oyligingizdan farzandingiz kontraktini toʻlasangiz — oʻsha pulga 12% soliq olinadimi?", ("Ha, 12%", "Yoʻq, ozod"), "Toʻgʻri javob — yoʻq, soliqdan ozod", "Oʻzingiz yoki 26 yoshgacha farzandingizning OTM kontrakti oylikdan toʻlansa, oʻsha summaga 12% daromad soligʻi olinmaydi. Ish joyidagi buxgalteriyaga ariza berasiz (Soliq kodeksi, soliq.uz, kun.uz)."))
DAYS.append((0, "Ipoteka va soliq", "Ipotekani oyligingizdan toʻlaysiz. Oʻsha pulga 12% soliq olinadimi?", ("Ha, olinadi", "Yoʻq, ozod"), "Toʻgʻri javob — yoʻq, ozod", "Ipoteka kreditini toʻlashga ketgan daromad 12% soliqdan ozod. 1-yanvardan imtiyoz avtomatik: ariza shart emas, my.soliq.uz orqali xabar keladi (Prezident farmoni, 19.05.2026)."))
DAYS.append((0, "Uy sotish soligʻi", "Uyingizni sotdingiz. Sotuv pulidan soliq toʻlaysizmi?", ("Ha, har doim 12%", "Egalik muddatiga bogʻliq"), "Toʻgʻri javob — egalik muddatiga bogʻliq", "Uy 36 oydan (3 yil) koʻp sizniki boʻlsa — soliq yoʻq, deklaratsiya ham shart emas. Kamroq boʻlsa — foydadan 12%: sotuv narxi minus sotib olish narxi (Soliq kodeksi 378-modda, kun.uz)."))
DAYS.append((0, "Uy hadya soligʻi", "Doʻstingiz sizga uy hadya qildi. Soliq toʻlaysizmi?", ("Yoʻq, hadya-ku", "Ha, toʻlanadi"), "Toʻgʻri javob — ha, toʻlanadi", "Soliq kodeksi 378-modda: hadya soliqdan ozod. Lekin uy, mashina va aksiya faqat yaqin qarindoshdan (ota-ona, farzand, er-xotin, aka-uka) olinsa ozod. Doʻstdan olingan uy — daromad (yuristpro.uz)."))
DAYS.append((0, "Talabaga ijara", "Kvartirangizni talabaga ijaraga berdingiz. 12% soliq toʻlaysizmi?", ('Ha, hammadek 12%', 'Yoʻq, soliqdan ozod'), "Toʻgʻri javob — soliqdan ozod", "Soliq kodeksi 378-modda: uy-joyni talabalarga ijaraga berishdan olingan daromadga soliq solinmaydi. Shart — ijara shartnomasini roʻyxatdan oʻtkazish. Boshqa ijarachidan — 12% (anhor.uz, buxgalter.uz)."))
DAYS.append((0, "Meros soligʻi", "Otangizdan meros uy qoldi. Undan 12% soliq toʻlaysizmi?", ("Ha, 12%", "Yoʻq, soliqsiz"), "Toʻgʻri javob — yoʻq, soliqsiz", "Soliq kodeksi 378-modda: meros tartibida olingan pul va mulk daromad soligʻidan ozod. Faqat uy, mashina yoki aksiya yaqin qarindosh boʻlmagan kishidan qolsa — soliq bor (gov.uz)."))
DAYS.append((0, "Homilador xodim", "Ish beruvchi homilador xodimni oʻz tashabbusi bilan ishdan boʻshata oladimi?", ("Ha, ogohlantirib", "Yoʻq, mumkin emas"), "Toʻgʻri javob — yoʻq, mumkin emas", "Mehnat kodeksi: homilador va 3 yoshgacha bolasi bor xodimni ish beruvchi tashabbusi bilan boʻshatish taqiqlanadi. Istisno — faqat korxona tugatilsa. Homiladorlik uchun boʻshatish — JK 148-modda (uza.uz, buxgalter.uz)."))
DAYS.append((0, "Haftalik ish vaqti", "Qonun boʻyicha bir haftada koʻpi bilan necha soat ishlash normal?", ("48 soat", "40 soat"), "Toʻgʻri javob — 40 soat", "Mehnat kodeksi: ish vaqtining normal davomiyligi haftasiga 40 soatdan oshmasligi kerak. Undan ortigʻi — ish vaqtidan tashqari ish, alohida toʻlanadi (lex.uz)."))
DAYS.append((0, "Bayram arafasi", "Bayram arafasida ish kuni qisqaradimi?", ("Ha, kamida 1 soatga", "Yoʻq, odatdagidek"), "Toʻgʻri javob — ha, kamida 1 soatga", "Mehnat kodeksi 187-modda: bayram arafasida ish kuni kamida 1 soatga qisqaradi, oylik kamaymaydi. Qisqartirib boʻlmasa — 1 soat qoʻshimcha dam yoki kamida 2 baravar haq (anhor.uz)."))
DAYS.append((0, "Tushlik tanaffusi", "Qonun boʻyicha tushlik tanaffusi qancha boʻlishi mumkin?", ("30 daqiqadan 2 soatgacha", "Faqat 1 soat"), "Toʻgʻri javob — 30 daqiqadan 2 soatgacha", "Mehnat kodeksi 204-modda: dam olish va ovqatlanish tanaffusi 30 daqiqadan kam va 2 soatdan koʻp boʻlmaydi. U ish vaqtiga kirmaydi, aniq vaqti ichki tartib qoidalarida yoziladi (norma.uz, lex.uz)."))
DAYS.append((0, "Oylikdan ushlab qolish", "Ish beruvchi oyligingizdan koʻpi bilan qanchasini ushlab qola oladi?", ("Koʻpi bilan 50%", "Xohlaganicha"), "Toʻgʻri javob — koʻpi bilan 50%", "Mehnat kodeksi: oylikdan ushlab qolishning umumiy miqdori ish haqining 50 foizidan oshmasligi kerak. Aliment kabi ayrim holatlar bundan mustasno (uza.uz, lex.uz)."))
DAYS.append((0, "Yil yakuni mukofoti", "Yil oxirida ishxona mukofot (bonus) berdi. Undan soliq olinadimi?", ("Yoʻq, bu sovgʻa", "Ha, 12%"), "Toʻgʻri javob — ha, 12%", "Soliq kodeksi 371-modda: mukofotlar mehnatga haq toʻlash tarzidagi daromadga kiradi. Ularga oylik kabi 12% daromad soligʻi solinadi (Soliq kodeksi 381-modda, lex.uz)."))
