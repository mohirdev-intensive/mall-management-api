# 01 — Birinchi brainstorm: foydalanuvchi, maqsad, funksiya, cheklov

- **Sana:** 2026-12-19
- **Ishtirokchilar:** dasturchi (Ilyos) va AI mentor. Buyurtmachi bilan to'g'ridan-to'g'ri suhbat bo'lmagan.
- **Manba:** `projects/mall-portal/inputs/` (TZ va 3 ta ovozli xabar). Dasturchining javoblari shu chatdan.

## Nima muhokama qilindi

AI dasturchiga 5 ta savol berdi (foydalanuvchi, maqsad, asosiy funksiya, 2 ta cheklov). Javoblar quyida.

## 1. Foydalanuvchilar

- Portal hamma uchun: mahalliy aholi, boshqa viloyat vakillari, xorijiy mehmonlar.
- Asosiy qismi telefon orqali ishlatadi, shuning uchun mobil birinchi (mobile-first) yondashuv.
- **Ochiq:** xorijiy mehmonlar uchun qaysi tillar kerak? Faqat o'zbek va rus, yoki ingliz ham? (OPEN_QUESTIONS #11)

## 2. Maqsad

- Xaridor sayt orqali o'ziga kerak tovar yoki xizmatni topa olishi kerak.
- Ijarachi o'z do'konini onlayn ko'rsatishi ham muhim, lekin bu dizayn bosqichida batafsil muhokama qilinadi.

## 3. Asosiy funksiyalar

- Portal savdo markazi uchun: turli sohalar (xizmat ko'rsatish, savdo-sotiq va hokazo) vakillari bo'lishi mumkin.
- Xaridor ularni topishi, bog'lanishi va savdo nuqtasiga borishi mumkin bo'lishi kerak.
- **Xarid qilish** alohida yondashuv bilan qaraladi. Portal xaridorni ijarachiga yo'naltiradi.
- **Marketplace:** ijarachilarga alohida, lekin portal bilan chambarchas bog'liq bo'lgan marketplace bo'ladi. Savdo-sotiq shu yerda bo'ladi. Batafsil keyinroq.
- **Ochiq:** marketplace MVP ga kiradimi yoki keyingi bosqichdami? Qaysi funksiyalar (savat, to'lov, yetkazish) kerak? (OPEN_QUESTIONS #12)

## 4. Ijarachilar va kabinet (muhim qaror)

- Har bir ijarachi do'konini **o'z shaxsiy kabineti** orqali boshqaradi: do'kon ma'lumoti, mahsulotlar, narxlar, taklif qilinadigan xizmatlar.
- Ijarachi do'konini **o'zi yuritadi**. Markaz xodimi do'kon savdosiga aralashmaydi.
- Portal mijoz va do'kon o'rtasida **ko'prik** vazifasini bajaradi.
- Barcha do'kon ma'lumotlari portalda ko'rsatiladi, **ayrimlaridan tashqari**.
- **Ochiq:** qaysi ma'lumotlar yashirin bo'ladi? Kabinetdagi ma'lumot tasdiqlanmasdan darhol chiqadimi, yoki admin tekshiradimi? TZ admin tasdig'ini talab qiladi, bu javob bilan ziddiyatda. (OPEN_QUESTIONS #13)

## 5. Cheklovlar

- **Muddat:** loyiha **2026-yil 27-dekabrgacha** yakunlanishi kerak. Bu TZ dagi 8–12 haftadan ancha qisqa.
- Demak MVP ni qat'iy qisqartirish kerak. Qaysi modul kech qolishi mumkinligini hal qilish kerak.
- **Ochiq:** 27-dekabrda nima topshiriladi: ishlaydigan demo, jonli sayt, yoki to'liq MVP? (OPEN_QUESTIONS #14)

## Qarorlar

- Ijarachi kabineti **veb-kabinet** bo'ladi (Telegram bot emas). Bu OPEN_QUESTIONS #1 ni yopadi. Qaror `docs/decisions.md` ga yozildi.
- Muddat 27-dekabr. Bu TZ muddatini almashtiradi (`decisions.md` ga yozildi).
- Ijarachi o'zi ma'lumot kiritadi, markaz xodimi savdoga aralashmaydi (dasturchi javobi, buyurtmachi tasdig'i kutilmoqda).

## Ochiq savollar

Hammasi `docs/OPEN_QUESTIONS.md` da: #2–#10 (buyurtmachi), #11–#14 (yangi).

## Keyingi qadam

- PRD ning "Maqsad" va "Foydalanuvchilar" bo'limlarini shu javoblar bo'yicha yangilash.
- Marketplace va admin moderatsiya haqidagi savollarga javob olish.
