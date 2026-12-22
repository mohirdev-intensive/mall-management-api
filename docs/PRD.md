# PRD — Product Requirements Document

> Faza 1 da birinchi versiya (nima va nega), Faza 3 da batafsil versiya.
> Stakeholder hal qilishi kerak bo'lgan savollar → `OPEN_QUESTIONS.md`. Taxminlar **ASSUMPTION** deb belgilanadi.

- **Versiya:** 0.1 · **Sana:** YYYY-MM-DD · **Holat:** draft

## 1. Muammo
<Qanday muammo bor, kimda, hozir qanday hal qilinyapti.>

## 2. Maqsad va muvaffaqiyat mezonlari
- Xaridor sayt orqali o'ziga kerak tovar yoki xizmatni topa olishi kerak (dasturchi javobi, 2026-12-19).
- Portal savdo markazi ijarachilari bilan xaridor o'rtasida ko'prik bo'ladi: ijarachini topish, bog'lanish, do'konga borish (dasturchi javobi).
- Ijarachi o'z do'konini onlayn ko'rsatadi. Bu dizayn bosqichida batafsil ko'riladi (dasturchi javobi).
- **Muddat:** 2026-12-27 (dasturchi javobi). Bu TZ dagi 8–12 haftadan qisqa, shu sababli MVP qisqartiriladi (`decisions.md`).
- **Ochiq:** muvaffaqiyat metrikalari (KPI) aniq emas. TZ §8 dagi KPI ro'yxati taklif sifatida qabul qilingan (ASSUMPTION).

## 3. Foydalanuvchilar (personas)
| Rol | Kim | Asosiy ehtiyoj |
|---|---|---|
| Xaridor | Mahalliy aholi, boshqa viloyat vakillari, xorijiy mehmonlar. Asosan telefon orqali | O'ziga kerak tovar yoki xizmatni tez topish, do'konga borish yo'lini bilish |
| Ijarachi | Savdo markazi do'konlari egalari (turli soha: savdo, xizmat ko'rsatish) | Do'konini onlayn ko'rsatish, mahsulot, narx va xizmatni o'zi yangilash |
| Markaz administratsiyasi | Savdo markazi xodimlari | Ijarachilar va qavatlar ro'yxatini boshqarish, do'kon savdosiga aralashmaslik (dasturchi javobi, 2026-12-19) |

## 4. Asosiy foydalanish ssenariylari (user stories)
- Men <rol> sifatida <nima qilmoqchiman>, chunki <nega>.

## 5. Funksional talablar
Manba belgilari: **TZ §n** = `projects/mall-portal/inputs/tz/TZ_UZ_RU.md` bo'limi; **V1/V2/V3** = ovozli xabar transkripsiyasi (1, 2, 3).

| ID | Talab | Muhimlik (Must/Should/Could) | Manba |
|---|---|---|---|
| F1 | Bosh sahifa: baner, ish vaqti, manzil, aloqa, do'kon qidiruvi, akciyalar bo'limiga havola. Asosiy ma'lumot 2–3 bosishda ochiladi | Must | TZ §3; V1 |
| F2 | Do'konlar katalogi: nom, kategoriya (erkaklar, ayollar, bolalar, poyabzal, kosmetika...) va qavat bo'yicha filtr hamda qidiruv. Natija xaritaga bog'langan | Must | TZ §3; V1 |
| F3 | Interaktiv qavat xaritasi: qavat tanlash, SVG zonalar, tanlangan do'kon rangda ajralib turadi, masshtab. Mobilda to'g'ri do'konni ko'rsatadi | Must | TZ §3, §6; V1 |
| F4 | Do'kon kartochkasi: foto, tavsif, ish vaqti, telefon, Telegram, qavat va joylashuv. Ma'lumot admin tomonidan tahrirlanadi | Must | TZ §3; V1, V2 |
| F5 | Akciyalar: muddat, shart, do'kon, baner. Muddati o'tgan akciya avtomatik yashirinadi | Must | TZ §3; V2 |
| F6 | Telegram bot: til tanlash, telefonni tasdiqlash, shaxsiy xabarlar (buyurtma, aloqa, akciya). Yangilik kanal orqali. Katalog va xarid saytda. Sayt bilan bitta ma'lumotlar bazasi | Must | TZ §3, §4; V2; decisions 2026-12-22 |
| F7 | Admin panel: do'konlar, qavatlar, akciyalar, rollar va kontent boshqaruvi. Barcha o'zgarishlar jurnalga yoziladi | Must | TZ §3, §5 |
| F8 | Ijarachi kabineti (veb): ijarachi o'z do'koni ma'lumotini (mahsulot, narx, xizmat, akciya) o'zi kiritadi va yuritadi. Yashirin maydonlar va admin tekshiruvi ochiq — OPEN_QUESTIONS #13. Qaror: `decisions.md` (2026-12-19) | Must | TZ §5; V2 |
| F9 | Analitika: sayt qidiruvi, kartochka ko'rishlari, akciya ko'rishlari, telefon/Telegram tugmasi bosilishi. Kun/hafta/oy kesimida hisobot | Must | TZ §3, §8; V1 |
| F10 | 4 til: o'zbek lotin, o'zbek kirill, rus, ingliz (hammasi majburiy kontentda). Interfeysda tilni almashtirish. Qidiruv 4 tilda; checkbox bilan bitta tilni tanlash mumkin | Must | TZ §6, §8 (TZ: o'zbek va rus; kirill va ingliz dasturchi qarori, 2026-12-22, OPEN #20) |
| F11 | Adaptiv dizayn: 360 px dan telefon, planshet va kompyuterda to'liq ishlaydi | Must | V2; TZ §8 |
| F12 | Telegram Mini App ichida xarita ochiladi (yoki mobil veb-sahifa) | Should | TZ §4 |
| F13 | Minimalistik, premium ko'rinish: haqiqiy foto va dron videosi. Video materiali buyurtmachidan keladi | Should | V1, V3; TZ §2 |
| F14 | Marketplace (umumiy platforma, Uzum Market kabi): har bir do'kon o'z mahsulotlari, savdosi va buyurtmalarini o'zi yuritadi. MVP: mahsulotlar, savat, buyurtma. Yetkazib berish va to'lov integratsiyasi keyingi bosqich, lekin tizim ularga tayyor bo'lishi kerak | Must | Buyurtmachi (2026-12-21, dasturchi qarori); OPEN #12 |

**ASSUMPTION:** MVP ro'yxati TZ dagi "Majburiy MVP" jadvaliga asoslangan. Marketplace (F14) MVP ga kiradi, lekin faqat mahsulot, savat va buyurtma. Yetkazib berish va to'lov (Click/Payme) keyingi bosqichga qoldi (TZ §9; OPEN #6 hali buyurtmachi tomonidan tasdiqlanmagan).

## 6. Nofunksional talablar
<Tezlik, foydalanuvchilar soni, xavfsizlik, til(lar), mobil, SEO, accessibility.>

## 7. Doiradan tashqari (Out of scope)
<Bu versiyada nima QILINMAYDI.>

## 8. Ekranlar / sahifalar ro'yxati
<Asosiy sahifalar va ulardagi elementlar.>

## 9. Texnik yo'nalish (Faza 3 da to'ldiriladi)
Batafsil: `ARCHITECTURE.md`, `decisions.md`.

## 10. Xavf va taxminlar
