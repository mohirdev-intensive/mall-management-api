# Rivojlanish bosqichlari (Stages)

> Faza 3. Muddat: 2026-12-21 dan 2026-12-27 gacha (7 kun). Har bosqich 0.5–1.5 kunlik ish.
> Stack (2026-12-21 qarori, `decisions.md`): backend Django + Django REST Framework, frontend React + TypeScript (Vite), baza PostgreSQL, admin faqat Django admin, bot aiogram.
> Har bosqich oxirida: VERSION + CHANGELOG + `scripts/docs_check.py` + git tag.
> Xavf: reja juda zich (React va DRF yangi, marketplace katta). Agar bosqich kechiksa, buyurtmachi bilan muhokama qilinadi (OPEN #15). Scope jim kesilmaydi.
> Sanalar taxminiy (ASSUMPTION): har bosqich bitta kunlik ish deb olingan.

## Stage 1 — Poydevor · 0.1.0 (21–22-kun)
**Maqsad:** Ikki ilova ishga tushadi: Django API (Docker da) va React frontend. PostgreSQL ulanadi, sozlamalar `.env` da. Kod `src/backend/` va `src/frontend/` da.
**Vazifalar:**
- [ ] Backend: Django + DRF loyiha (`src/backend/`), `requirements.txt`, PostgreSQL ulash, `.env.example`
- [ ] Backend: `GET /api/v1/health/` → 200 va versiya
- [ ] Backend: Docker (`src/backend/Dockerfile`, repo ildizida `docker-compose.yml`): `docker compose up --build` da API va PostgreSQL ishlaydi
- [ ] Backend: CORS (`DJANGO_CORS_ALLOWED_ORIGINS`), chunki frontend Netlify da alohida originda turadi
- [ ] Frontend: Vite + React + TypeScript (`src/frontend/`), `npm run dev` ishlaydi
- [ ] Frontend: API manzili `VITE_API_BASE_URL` dan olinadi; API chaqiruvi sahifada ko'rinadi (ulanish tekshiruvi)
- [ ] Frontend: `netlify.toml` (build sozlamalari, Netlify ga tayyor)
- [ ] Til sozlamalari: uz-lat, uz-cyr, ru, en (i18n skelet, backend va frontend)
- [ ] Testlar: health va CORS testlari; frontend build va lint xatosiz o'tadi
**DoD:** `docker compose up` da API `/api/v1/health/` 200 qaytaradi; frontend `npm run dev` da API dan javob oladi (CORS bilan); tag `v0.1.0`.

## Stage 2 — Ma'lumot modeli va admin · 0.2.0 (22-kun)
**Maqsad:** Qavat, kategoriya, do'kon, mahsulot/xizmat, akciya modellari; admin 4 tilda kiritadi (Django admin, mobilda ham ishlaydi).
**Vazifalar:**
- [x] Modellar (ARCHITECTURE 3-bo'lim): Mall, Floor, Category, Shop, Item, Promotion (+ FloorPhoto, ShopPhoto, InstagramPost, Notification)
- [ ] Til maydonlari: name_uz_lat, name_uz_cyr, name_ru, name_en. Hammasi majburiy (decisions 2026-12-22). Buyurtmachi tasdig'i OPEN #20 da kutilmoqda (ASSUMPTION)
- [ ] Qidiruv: standart 4 maydonda; checkbox bilan bitta tilda (keyingi qadam: API yoki admin qidiruvi)
- [x] Django admin: ro'yxatlar, qidiruv, filtr (ikki sayt: /admin/ va /tenant/). Mobil ko'rinish: tekshirilmagan
- [x] Migratsiyalar, demo ma'lumot yuklash (fixture: core/fixtures/demo_catalog.json)
- [x] Testlar: model `__str__`, akciya muddati, ijarachi boshqa do'konni ko'rmasligi (46 test)
**DoD:** admin dan do'kon yaratish mumkin (telefon brauzerida ham); testlar o'tadi; tag `v0.2.0`.

## Stage 3 — API va sayt: katalog, qidiruv, kartochka · 0.3.0 (23-kun)
**Maqsad:** Xaridor React saytida do'konni topadi.
**Vazifalar:**
- [ ] DRF: `/api/v1/categories/`, `/api/v1/shops/` (qidiruv, kategoriya va qavat filtri, pagination), `/api/v1/shops/{id}/`
- [ ] React: bosh sahifa (baner, manzil, ish vaqti, qidiruv)
- [ ] React: katalog sahifasi, filtr va qidiruv (tanlangan til bo'yicha)
- [ ] React: do'kon kartochkasi (foto, tavsif, telefon, Telegram, qavat)
- [ ] Til almashtirish (4 til) va mobil moslash (360 px)
- [ ] Testlar: API qidiruv va filtr testi; frontend asosiy oqim testi
**DoD:** telefonda katalogdan do'konga 3 bosish ichida yetish; tag `v0.3.0`.

## Stage 4 — Qavat xaritasi · 0.4.0 (24–25-kun)
**Maqsad:** Do'konni React xaritasida ko'rsatish, zoom va pan bilan.
**Vazifalar:**
- [ ] Qavat SVG ni admin yuklaydi, SVG sanitizatsiya (script va xavfli elementlarni olib tashlash) backend da
- [ ] React: SVG xarita komponenti, do'kon shakllari `data-store-id` bilan bog'lanadi
- [ ] Zoom va pan: `react-zoom-pan-pinch` (tavsiya, pastda sabab). Qaror OPEN #19 da
- [ ] Qavat tanlash, do'konni bosish → kartochka va rangda ajratish
- [ ] Kartochkadan "Xaritada ko'rish"
- [ ] Testlar: do'kon bosilganda to'g'ri ID olinadi
**Bog'liqlik:** qavat chizmalari va do'kon poligonlari buyurtmachidan kerak (OPEN #23). Bo'lmasa, bosqich ikki qavat bilan demo qilinadi.
**DoD:** telefonda xaritada to'g'ri do'kon ajraladi; tag `v0.4.0`.

## Stage 5 — Ijarachi kabineti · 0.5.0 (25-kun)
**Maqsad:** Ijarachi o'z do'konini o'zi yuritadi (React kabinet, DRF API).
**Vazifalar:**
- [ ] Login: ASSUMPTION — Django session auth (cookie), React bilan bir domen orqali. Token emas, chunki 2FA keyingi bosqichda
- [ ] Group `tenant`, DRF permission: faqat o'z do'koni
- [ ] Kabinet (React): mahsulot/xizmat/akciya qo'shish va tahrirlash
- [ ] `TENANT_PUBLISH_MODE` (immediate/approval), hozir immediate (2026-12-19 qarori)
- [ ] Testlar: boshqa do'konni o'zgartirib bo'lmaydi (API darajasida)
**DoD:** ruxsat testi o'tadi; tag `v0.5.0`.

## Stage 5b — Marketplace: mahsulot, savat, buyurtma · 0.5.1 (25–26-kun)
**Maqsad:** Xaridor savatga mahsulot qo'shadi va buyurtma beradi; har bir do'kon o'z buyurtmalarini ko'radi. Yetkazish va to'lov keyingi bosqich (2026-12-21 qarori).
**Vazifalar:**
- [ ] Modellar: Cart, CartItem, Order, OrderItem (ARCHITECTURE 3.1); `Order.status`; to'lov va yetkazish uchun hook joylari
- [ ] DRF: savat (qo'shish, o'zgartirish), checkout (savatdagi do'konlar bo'yicha bir nechta Order)
- [ ] React: savat sahifasi va buyurtma berish oqimi
- [ ] Ijarachi kabineti (React): o'z buyurtmalari ro'yxati va status o'zgartirish
- [ ] Testlar: boshqa do'kon buyurtmasini ko'rib bo'lmaydi; narx snapshot
**DoD:** buyurtma yaratiladi va do'kon kabinetida ko'rinadi; tag `v0.5.1`.
**Eslatma:** marketplace to'liq qoladi (2026-12-21 qarori). Hajm katta: agar 26-kungacha tugamasa, muddat buyurtmachi bilan muhokama qilinadi (OPEN #15).

## Stage 6 — Telegram bot (universal, option A) · 0.6.0 (26-kun)
**Maqsad:** Bot telefonni tasdiqlaydi, shaxsiy xabarlar (buyurtma, aloqa, akciya) yuboradi. Katalog va xarid saytda, yangilik kanalda (decisions 2026-12-22).
**Vazifalar:**
- [ ] aiogram, `/start`, til tanlash (uz-lat, uz-cyr, ru, en); bot bir xil PostgreSQL modellarini o'qiydi
- [ ] Telefonni kontakt orqali tasdiqlash (xaridor ro'yxatdan o'tishi uchun)
- [ ] Shaxsiy xabarlar: buyurtma holati, do'kon aloqasi, akciya (botni boshlaganlarga)
- [ ] Yangilik kanali (Telegram kanal), bot emas
- [ ] Katalog, xarita va savat botda yo'q, saytda
**DoD:** botda do'kon topiladi va kartochka ochiladi; tag `v0.6.0`.

## Stage 7 — Tayyorlash va deploy · 1.0.0 (27-kun)
**Maqsad:** Ishlaydigan demo, hujjatlar.
**Vazifalar:**
- [ ] Demo ma'lumot (namunaviy), skrinshotlar
- [ ] Frontend: Netlify ga deploy, `VITE_API_BASE_URL` Netlify da; Netlify manzili backend CORS ro'yxatiga qo'shiladi
- [ ] Backend: DigitalOcean serverida Docker bilan deploy (`docker compose up -d --build`, sirlar serverdagi env faylda), HTTPS, `/api/v1/health/` 200 (ASSUMPTION: TLS reverse proxy)
- [ ] Demo: mavjud DigitalOcean serverida (OPEN #21 qarori), `docs/DEPLOY.md`, rollback. Jonli hosting buyurtmachi bilan kelishiladi
- [ ] README (haqiqiy holat), `TODOS.md` yopish
**DoD:** demo havola ishlaydi; `/api/v1/health/` 200; tag `v1.0.0`.

## Keyingi bosqich (27-dekabrdan keyin)
- 2FA (OPEN #22)
- Yetkazish va to'lov integratsiyasi (OPEN #6)
- Analitika (OPEN #16)
- Xarita yo'l ko'rsatish (marshrut, graf): ARCHITECTURE hujjatlarida batafsil
