# Rivojlanish bosqichlari (Stages)

> Faza 3. Muddat: 2026-12-20 dan 2026-12-27 gacha (7 kun). Har bosqich 0.5–1.5 kunlik ish.
> Har bosqich oxirida: VERSION + CHANGELOG + `scripts/docs_check.py` + git tag.
> Xavf: bu reja juda zich. Agar 0.5.0 gacha kechikilsa, 0.6.0 (bot) sodda minimal versiyaga tushiriladi, bu buyurtmachi bilan kelishiladi.

## Stage 1 — Poydevor · 0.1.0 (1-kun, 2026-12-20/21)
**Maqsad:** Django loyiha ishga tushadi, PostgreSQL ulanadi, sozlamalar `.env` da.
**Vazifalar:**
- [ ] Virtual muhit, `requirements.txt`, Django loyiha yaratish
- [ ] PostgreSQL (lokal) ulash, `.env.example` bilan sozlamalar
- [ ] `GET /health/` → 200 va versiya
- [ ] Til sozlamalari: uz, ru (i18n skelet)
- [ ] Bitta test: `/health/` javob beradi
**Tayyor deb hisoblanadi (DoD):**
- [ ] `python manage.py runserver` ishlaydi, `/health/` 200
- [ ] test o'tadi
- [ ] VERSION = 0.1.0, CHANGELOG, tag `v0.1.0`

## Stage 2 — Ma'lumot modeli va admin · 0.2.0 (2-kun, 2026-12-22)
**Maqsad:** Qavat, kategoriya, do'kon, mahsulot/xizmat, akciya modellari; admin 3 tilda kiritadi.
**Vazifalar:**
- [ ] Modellar (ARCHITECTURE 3-bo'lim)
- [ ] 3 tilli maydonlar (uz-lat, uz-cyr, ru) va admin formasi
- [ ] Migratsiyalar, admin ro'yxatlari, qidiruv admin ichida
- [ ] Testlar: model `__str__`, akciya muddati tekshiruvi
**DoD:** admin dan do'kon yaratish mumkin; testlar o'tadi; tag `v0.2.0`.

## Stage 3 — Sayt: katalog, qidiruv, kartochka · 0.3.0 (3–4-kun, 2026-12-23/24)
**Maqsad:** Xaridor do'konni topadi.
**Vazifalar:**
- [ ] Bosh sahifa: baner, manzil, ish vaqti, qidiruv
- [ ] Katalog: qidiruv (til bo'yicha), kategoriya va qavat filtri
- [ ] Do'kon kartochkasi: foto, tavsif, telefon, Telegram, qavat
- [ ] Mobil moslash (360 px)
- [ ] Testlar: qidiruv va filtr natijasi
**DoD:** telefonda katalogdan do'konga 3 bosish ichida yetish; tag `v0.3.0`.

## Stage 4 — Qavat xaritasi · 0.4.0 (5-kun, 2026-12-25)
**Maqsad:** Do'konni xaritada ko'rsatish.
**Vazifalar:**
- [ ] Qavat SVG yuklash (admin), `zone_id` bo'yicha bog'lash
- [ ] Qavat tanlash, do'konni bosish → rangda ajratish
- [ ] Kartochkadan "Xaritada ko'rish"
- [ ] ASSUMPTION: vanilla JS. OPEN #19 bo'yicha o'zgarsa, shu bosqichda almashtiriladi.
**DoD:** telefonda xaritada to'g'ri do'kon ajraladi; tag `v0.4.0`.

## Stage 5 — Ijarachi kabineti · 0.5.0 (6-kun, 2026-12-26)
**Maqsad:** Ijarachi o'z do'konini o'zi yuritadi.
**Vazifalar:**
- [ ] Login, group `tenant`, faqat o'z do'koni
- [ ] Mahsulot/xizmat/akciya qo'shish va tahrirlash
- [ ] `TENANT_PUBLISH_MODE` (immediate/approval)
- [ ] Ruxsat testi: boshqa do'konni o'zgartirib bo'lmaydi
- [ ] 2FA keyingi bosqichda (2026-12-21 qarori, OPEN #22), bu stage ga kirmaydi
**DoD:** ruxsat testi o'tadi; tag `v0.5.0`.

## Stage 5b — Marketplace: mahsulot, savat, buyurtma (REJALASHTIRILMAGAN)
**Maqsad:** Xaridor savatga mahsulot qo'shadi va buyurtma beradi; har bir do'kon o'z buyurtmalarini ko'radi.
**Vazifalar:**
- [ ] Cart, CartItem, Order, OrderItem modellari (ARCHITECTURE 3.1); Order.status
- [ ] Savat sahifasi, checkout: savatdagi do'konlar bo'yicha bir nechta Order
- [ ] Ijarachi kabinetida buyurtmalar ro'yxati va status o'zgartirish
- [ ] Testlar: boshqa do'kon buyurtmasini ko'rib bo'lmaydi; narx snapshot
**DoD:** buyurtma yaratiladi va do'kon kabinetida ko'rinadi; tag `v0.5.1` (yoki kelishilgan versiya).
**Eslatma:** marketplace to'liq qoladi (2026-12-21 qarori): savat, buyurtma, kabinetda buyurtma holati. Muddat xavfi yuqori. Agar 5b 2026-12-26 gacha tugamasa, muddat buyurtmachi bilan muhokama qilinadi (OPEN #15).

## Stage 6 — Telegram bot (minimal) · 0.6.0 (6–7-kun, 2026-12-26)
**Maqsad:** Bot do'kon qidiruvi va aloqa ma'lumotini beradi. Minimal versiya (2026-12-21 qarori, `decisions.md`).
**Vazifalar:**
- [ ] aiogram, `/start`, til tanlash (uz, ru, en)
- [ ] Qidiruv matni → do'kon ro'yxati (nom, qavat, telefon)
- [ ] Do'kon kartochkasi: manzil va aloqa tugmasi
- [ ] Akciyalar va marketplace (savat/buyurtma) botda yo'q, keyingi bosqich
**DoD:** botda do'kon topiladi va kartochka ochiladi; tag `v0.6.0`.

## Stage 7 — Tayyorlash va deploy · 1.0.0 (7–8-kun, 2026-12-27)
**Maqsad:** Ishlaydigan demo, hujjatlar.
**Vazifalar:**
- [ ] Demo ma'lumot (namunaviy), skrinshotlar
- [ ] Demo: mavjud DigitalOcean serverida (OPEN #21 qarori), `docs/DEPLOY.md`, rollback. Jonli hosting buyurtmachi bilan kelishiladi
- [ ] README (haqiqiy holat), `TODOS.md` yopish
**DoD:** jonli havola ishlaydi; `/health/` 200; tag `v1.0.0`.
