# Arxitektura

> Faza 3. Asos: `docs/RESEARCH.md` va `docs/decisions.md`. Har bir muhim tanlov `decisions.md` da.
> Holat: 2026-12-20. Bu loyiha 27-dekabrgacha asosiy qism bilan chegaralangan (OPEN_QUESTIONS #15, #17).

## 1. Umumiy ko'rinish

```mermaid
flowchart LR
  Xaridor[Xaridor: telefon/kompyuter] --> Site[React sayt: katalog, xarita, savat]
  Xaridor --> Bot[Telegram bot: aiogram]
  Site --> API[Django REST API]
  Ijarachi[Ijarachi] --> Tenant["/tenant/: Django admin (TOTP)"]
  Admin[Markaz admin] --> MallAdmin["/admin/: Django admin (TOTP)"]
  API --> DB[(PostgreSQL)]
  Bot --> DB
  Tenant --> DB
  MallAdmin --> DB
  Telegram[Telegram API] <--> Bot
```

Bitta Django loyiha: API va ikkita admin sayt (`/admin/` markaz uchun, `/tenant/` ijarachilar uchun), bitta PostgreSQL. React sayt alohida loyiha va faqat API orqali ishlaydi. Bot alohida jarayon (aiogram), bir xil modellarni o'qiydi.

## 2. Komponentlar

| Komponent | Vazifa | Texnologiya | Qaror |
|---|---|---|---|
| Frontend (sayt) | Bosh sahifa, katalog, qidiruv, do'kon kartochkasi, qavat xaritasi, dizayn | React + TypeScript (Vite), SVG xarita | `decisions.md` 2026-12-21 |
| API | Frontend va bot uchun ma'lumot | Django REST Framework | `decisions.md` 2026-12-21 |
| Ijarachi konsoli | Ijarachi o'z do'konini kiritadi va tahrirlaydi (faqat o'z do'koni) | Django admin, ikkinchi sayt `/tenant/`, queryset orqali ruxsat, TOTP 2FA | 2026-12-22 (decisions) |
| Markaz admin | Do'konlar, qavatlar, kategoriyalar, akciyalar, foydalanuvchilar | Django admin, `/admin/`, TOTP 2FA. Mobilda ishlashi ASSUMPTION: tekshirilmagan | 2026-12-21, 2026-12-22 |
| Bot | Telefon tasdiqlash, buyurtma xabarlari, akciya kanalga tasdiqlash. Katalog va xarid saytda (bo'lim 9) | aiogram + Celery + Redis | 2026-12-22 |
| Akkaunt | Telefon bilan login, ro'yxatdan o'tish, email va Telegram tasdiqlash, parolni tiklash | Django custom User + DRF API | 2026-12-22 (decisions) |
| Savat va buyurtma | Savat, checkout (do'konga qarab buyurtma), buyurtmalar ro'yxati | DRF API: `/cart/`, `/orders/` | 2026-12-22 (decisions) |
| 2FA | Admin va ijarachi uchun TOTP (ilova kodi) | `django-otp` (versiya va holati tekshiriladi, tanlashdan oldin) | OPEN_QUESTIONS #22 |
| Rate limit | Login, ro'yxatdan o'tish, parolni tiklash uchun so'rovlar sonini cheklash | DRF throttling | AGENTS.md §7 |
| Ma'lumot | Barcha ma'lumot | PostgreSQL | 2026-12-20 |
| Xarita | Qavat SVG, do'konni bosish va ajratish | React, `react-zoom-pan-pinch` | OPEN_QUESTIONS #19 (tasdiqlangan) |

## 3. Ma'lumot modeli (asosiy)

```mermaid
erDiagram
  FLOOR ||--o{ SHOP : "joylashgan"
  CATEGORY ||--o{ SHOP : "turkum"
  SHOP ||--o{ ITEM : "mahsulot/xizmat"
  SHOP ||--o{ PROMOTION : "akciya"
  USER }o--o{ SHOP : "ijarachi (kabinet)"
```

| Model | Maydonlar (asosiy) | Izoh |
|---|---|---|
| Floor | mall, number, name_* (4 til), description_* (4 til, majburiy), map_svg (fayl), order, is_published | Qavat; xarita yuklanmaguncha yashirin. Tavsif qidiruvda kichik detal sifatida chiqadi |
| Category | slug, name_* (4 til), order | Yassi ro'yxat; ierarxiya keyinroq |
| Shop | is_featured (faqat markaz), slug, name_* (4 til), description_* (4 til), floor, zone_id (SVG id), category, phone, telegram, instagram, website, opens_at, closes_at, status (draft/published), is_active, tenants (ManyToMany User) | Do'kon. Soft delete: is_active. Ijarachi faqat o'z do'konini ko'radi |
| Item | shop, kind (product/service), name_uz_lat, name_ru (majburiy), name_uz_cyr, name_en (ixtiyoriy), price_type (fixed/from/ask), price (butun so'm), sellable_quantity (do'kon tasdiqlagan sotuvga tayyor soni, ombor emas), is_available, image (5 MB gacha) | unavailable_message_* va deleted_message_* (tugagan va o'chirilgan mahsulot xabari, 4 til; tillar OPEN #26 ga bog'liq) | 2026-12-22 |
| Promotion | shop, items (ManyToMany), title_* (4 til), discount_percent, banner, starts_at, ends_at, is_pinned, status, channel_sent_at | Muddati o'tsa chiqmaydi (queryset filtri, cron emas) |
| Mall | name_* (4 til), address_* (4 til), phone, opens_at, closes_at, latitude, longitude, website, instagram | Savdo markazi. Odatda bitta qator. Mall instagrami saytda postlarini ko'rsatadi |
| FloorPhoto | floor, image, order | Qavat uchun ko'p rasm |
| Space | floor, zone_id, status (for_rent/opening_soon/repair), area_m2, phone; (floor, zone_id) unique | Xaritadagi bo'sh joy; faqat markaz admini boshqaradi |
| ShopPhoto | shop, image, order | Do'kon uchun ko'p rasm, doimiy qo'shiladi |
| InstagramPost | mall yoki shop (bittasi), url, kind (post/video), order, is_published | Instagram post/video havolasi, saytda ko'rsatiladi |
| Notification | user, channel (telegram/email/web), title, body, promotion, status, sent_at | Xabarlar navbati va tarixi. Buyurtma holati xabari qurildi |
| User | phone (noyob), email, role (customer/tenant/admin), phone_verified, email_verified, telegram_id, telegram_linked (hisoblanadi) | Django custom User (AbstractUser). Xaridor sotib olishi uchun telefon yoki email tasdiqlangan bo'lishi kerak (decisions 2026-12-22) |

### 3.1 Marketplace (savat va buyurtma, F14)

| Model | Maydonlar (asosiy) | Izoh |
|---|---|---|
| Cart | user (FK, faqat tasdiqlangan xaridor), created_at | Bir foydalanuvchi uchun bitta savat. Mehmon (anonim) savati yo'q |
| CartItem | cart, item (Item), quantity | Bir savatda turli do'konlar mahsuloti bo'lishi mumkin |
| Order | number, user (FK), shop (FK), status (new/accepted/ready/done/cancelled), buyer_phone, buyer_email (checkout paytidagi nusxa), total, has_unpriced_items, created_at | Bitta buyurtma = bitta do'kon. Checkout savatni do'konga qarab bir nechta Order ga bo'ladi |
| OrderItem | order, item (FK, o'chirilsa NULL), name_uz_lat, name_uz_cyr, name_ru, name_en (checkout paytidagi nusxa), unit_price (butun so'm, NULL = narxi do'kondan so'raladi), price_type, quantity | Nom va narx checkout paytida nusxalanadi. Chiqarishda foydalanuvchi tanlagan til olinadi (bo'sh bo'lsa uz-lat). Tarix o'zgarmaydi (decisions 2026-12-22, B variant) |

**Kengaytirish uchun tayyorlik (keyingi bosqich):** `Order.status` holatlari (new, confirmed, delivered, cancelled) oldindan belgilanadi. To'lov va yetkazib berish uchun alohida interfeys (`PaymentProvider`, `DeliveryProvider`) keyin qo'shiladi, hozir faqat nuqta (hook) sifatida joy qoldiriladi. Bu `decisions.md` 2026-12-21 qaroriga kiradi.

**Qidiruv:** ma'lumot 4 tilda kiritiladi (`name_uz_lat`, `name_uz_cyr`, `name_ru`, `name_en`). Standart qidiruv 4 maydonning hammasida `icontains` bilan ishlaydi. Checkbox bilan faqat tanlangan til bo'yicha qidirish mumkin. Transliteratsiya kutubxonasi kerak emas (`decisions.md` 2026-12-20, 2026-12-22). PostgreSQL ning `pg_trgm` kengaytmasi keyinga qoldiriladi.

## 4. Rollar va ruxsatlar

Rol `User.role` maydonida (`customer`, `tenant`, `admin`). Django guruhlari ishlatilmaydi (decisions 2026-12-22).

| Rol | Kim | Nima qila oladi | Qayerda |
|---|---|---|---|
| Xaridor (customer) | Mijoz | Katalog, savat, buyurtma, fikr (tasdiqlangan bo'lsa) | Sayt, API, bot |
| Ijarachi (tenant) | Do'kon egasi | O'z do'koni: matn, aloqa, rasm, video, mahsulot, aksiya, buyurtma, nashr qilish; fikrga javob va shikoyat; aksiyani kanalga yuborish; o'z kunlik hisoboti | `/tenant/` (TOTP), bot |
| Markaz admini (admin) | Markaz xodimi | Faqat markaz: ma'lumot, rasm, video, yangilik, qavat, kategoriya, Instagram, markaz haqidagi fikrlar, «aloqa», `/news`. Do'kon bo'yicha: ochish, qavat, joy, kategoriya, ijarachi, faol/nofaol. Ijarachi hisobini ochadi | `/admin/` (TOTP), bot |
| Superuser | Texnik administrator (dasturchi) | Hamma narsa; shikoyat qilingan fikrni yashiradi | `/admin/` |

Qoidalar (decisions 2026-12-25):
- Ruxsatlar `models.py` dagi ro'yxatlarda (`MALL_ADMIN_PERMISSIONS`, `TENANT_PERMISSIONS`). Chegaralar `test_roles.py` da testlanadi.
- Ijarachi faqat o'zi bog'langan do'konlarni ko'radi (`Shop.tenants`). `/tenant/` ga faqat ijarachi kiradi.
- Markaz admini mahsulot, aksiya va buyurtmalarni ko'rmaydi.
- Markaz admini yangi do'konni qoralama qilib ochadi; matnni yozib, ijarachi nashr qiladi.

**Auth:** custom User (telefon bilan). API: JWT (access token xotirada, refresh token httpOnly cookie'da, rotation va blacklist). Ikki admin sayt (`/admin/`, `/tenant/`): Django sessiyasi va TOTP 2FA (decisions 2026-12-22). Xaridor uchun 2FA yo'q. Barcha ID lar UUID4.

## 5. Asosiy oqimlar

**Ro'yxatdan o'tmagan mehmon:** katalog, do'kon sahifasi va xarita ochiq, login talab qilinmaydi. Savat va buyurtma faqat tasdiqlangan akkaunt uchun.

**a) Xaridor do'konni qidiradi**
1. Qidiruv so'rovi (til bo'yicha ham, bo'lmasa hammasi) → `Shop` filtr (`icontains`, kategoriya, qavat).
2. Natija ro'yxati → do'kon kartochkasi.
3. Kartochkada "Xaritada ko'rish" → qavat SVG, `zone_id` bo'yicha do'kon ajratiladi.

**b) Ijarachi o'z do'konini yangilaydi**
1. Login → kabinet → o'z `Shop` ini ochadi (boshqaning do'koni 404).
2. Mahsulot/akciya qo'shadi.
3. Saqlash: `TENANT_PUBLISH_MODE`ga qarab: `immediate` → darhol chiqadi; `approval` → `is_published=False` holatda admin tasdiqlaydi (hozir `immediate`, `decisions.md` 2026-12-20).

**c) Bot foydalanuvchisi** (decisions 2026-12-22)
1. `/start` → til tanlash (uz-lat, uz-cyr, ru, en).
2. Telefonni tasdiqlash: kontakt tugmasi orqali. Parol saytda o'rnatiladi, botda yozilmaydi.
3. Shaxsiy xabarlar: buyurtma holati, do'kon aloqasi, botni boshlagan xaridor uchun akciya.
4. Katalog, savat va xarid saytda ham, botda ham; xarita faqat saytda. Yangiliklar Telegram kanali orqali (hammaga ochiq).
Telegram'siz xaridor email orqali tasdiqlanadi.

**e) Akciya chiqishi** (OPEN #24, 2026-12-22)
1. Do'kon egasi (`/tenant/`) akciyani kiritadi va o'zi belgilaydi (muddat, mahsulot, baner).
2. Akciya darhol saytda chiqadi. Markaz admini akciyaga aralashmaydi va yashira olmaydi.
3. Muddati o'tsa, akciya avtomatik chiqmaydi (queryset filtri).

## 6. Muhim talablar (TZ dan)

- Mobil birinchi (360 px). Xarita telefonda bosiladi. Real telefonda tekshiruv Stage 7 oldidan.
- HTTPS, rol asosida kirish, kiritishni tekshirish. Django ORM SQL injection ni oldini oladi. SVG yuklashda xavfsizlik tekshiruvi (`svg_validation.py`).
- 2FA (TOTP) admin va ijarachi konsoli uchun (decisions 2026-12-22). Xaridor uchun yo'q.
- Xaridordan faqat telefon va email yig'iladi, tasdiqlash uchun. Telegram ID faqat xaridor botni o'zi bog'laganda saqlanadi, bot xabarlari uchun (OPEN #7).
- Maxfiy sozlamalar `.env` da, kodda yo'q. Git tarixida sir yo'q (AGENTS.md §7).
- Rate limit (DRF throttling): login, ro'yxatdan o'tish, parolni tiklash uchun 10 so'rov/daqiqa; boshqa ochiq so'rovlar uchun 300/daqiqa.
- Auth va ochiq so'rovlar (login, savat, buyurtma) deploydan oldin alohida xavfsizlik ko'rib chiqishidan o'tadi (AGENTS.md §7).
- Zaxira nusxa (backup): PostgreSQL uchun kunlik nusxa. Stage 7 da.
- Testlar: qidiruv, ruxsat (ijarachi boshqa do'konni o'zgartira olmaydi), akciya muddati, til, buyurtmadagi nom tilda chiqishi, o'chirilgan mahsulot nomi saqlanishi.

## 7. Hosting va joylashtirish

Ikki alohida joy (decisions 2026-12-21):

- **Frontend (React):** Netlify. Netlify "Base directory" = `src/frontend`; build `npm run build`, papka `dist`. Netlify da `VITE_API_BASE_URL` = API manzili (ochiq qiymat, sir emas).
- **Backend (Django API + admin) va PostgreSQL:** DigitalOcean serveri, Docker da (`docker-compose.yml`). Ma'lumotlar volume da, sirlar serverdagi env faylda, git da emas.
- **CORS:** `DJANGO_CORS_ALLOWED_ORIGINS` = Netlify sayt manzili. HTTPS da admin uchun `DJANGO_CSRF_TRUSTED_ORIGINS` = API manzili.
- **Qaror (2026-12-22):** HTTPS uchun Caddy reverse proxy (sertifikatni o'zi oladi va yangilaydi). Domen bor, lekin avval lokal ishlatiladi (docker compose), keyin serverga ko'chiriladi.
- **Zaxira nusxa va rollback (ASSUMPTION, Stage 7 da tekshiriladi):** serverda HTTPS (TLS, reverse proxy), domen, zaxira nusxa (backup), rollback. Jonli hosting va narx buyurtmachi bilan kelishiladi (OPEN_QUESTIONS #21).

Demo muddati 27-dekabr. Tanlov 5-fazada (Ship) yakunlanadi, lekin deploy 7-bosqichda (Stage 7, v1.0.0) qilinadi.

## 9. Telegram bot tizimi

Bitta bot, bitta token. Lokal: polling. Server: webhook (decisions 2026-12-22).

**Komponentlar**

| Komponent | Vazifa |
|---|---|
| Bot konteyneri (aiogram) | Xabarlarni qabul qiladi: `/start`, kontakt, admin tugmalari. `BOT_MODE=polling` yoki `webhook` |
| Celery worker | Xabarlarni yuboradi (buyurtma, tasdiqlash so'rovi, kanal posti). Navbatdan oladi |
| Redis | Navbat. Faqat Docker ichida, portsiz, parol `.env` da (decisions 2026-12-22) |
| Django | Voqea bo'lganda navbatga yozadi (`transaction.on_commit` dan keyin) |
| Caddy | Server: `/telegram/webhook` yo'lini bot konteynerga yo'naltiradi |

**Qoida:** bir vaqtda faqat bitta muhit (lokal yoki server) bot tokenini qabul qiladi. Server ishlayotganda lokalda bot ishga tushirilmaydi. Lokal polling boshlanganda webhook o'chiriladi (`deleteWebhook`), server webhook o'rnatadi (deploy da `setWebhook`).

**Oqimlar**

a) **Telefon tasdiqlash:** sayt `TelegramLinkCode` yaratadi → xaridor `t.me/<bot>?start=<kod>` ni ochadi → kontakt yuboradi → telefon hisobdagi bilan solishtiriladi → bot 6 xonali kod beradi → xaridor saytga kiritadi → `telegram_id` saqlanadi. Shunday kod buyurtma berishda va parolni tiklashda ham so'raladi (`VerificationCode`: faqat hash, 5 daqiqa, 5 urinish). Botdan berilgan buyurtmada kod so'ralmaydi.

b) **Buyurtma holati:** holat o'zgarganda `Notification` (pending) yoziladi → Celery xaridorga yuboradi (`telegram_id` bo'lsa). Bo'lmasa xabar email ga (keyingi bosqich).

c) **Akciya kanalga:** do'kon egasi akciyani e'lon qiladi → sayt darhol ko'rsatadi → bot o'sha do'kon ijarachisidan so'raydi → u **Tasdiqlash** bossa, post kanalga chiqadi, `channel_sent_at` yoziladi (0.11.0; markaz admini qatnashmaydi).

d) **Yangilik:** markaz kanalidagi postlar (qo'lda yoki akciya orqali) hammaga ochiq.

**Bot imkoniyatlari (2026-12-22 qarori; markaz admini va ijarachi vazifalari 0.11.0 da ajratildi, 4-bo'limga qarang)**

Xaridor:
- Katalog ko'rish botda: kategoriya tanlash va qavat tanlash, keyin do'kon nomlari tugma ko'rinishida chiqadi. `/search <nom>` ham bor.
- Savatni botda ko'rish va tahrirlash (miqdor). Botdan buyurtma berish kodsiz, tasdiqlash tugmasi bilan (2026-12-24).
- Buyurtma holatini ko'rish (`/orders`).
- Xabar olishni yoqish yoki o'chirish (xaridor nazorati).
- Aloqa: xabar bot orqali mall adminiga yetadi, admin javobi xaridorga qaytadi (OPEN #27, A variant). Faqat bog'langan xaridor yozadi, spam cheklovi bor.

Markaz admini:
- Akciyani kanalga chiqarishni tasdiqlash yoki rad etish (tugmalar).
- Kanalga yangilik yuborish (bot orqali, kanal uchun).
- Kunlik hisobot (buyurtmalar soni, do'konlar bo'yicha).
- Yuborilmagan xabarlar (`failed`) haqida ogohlantirish.

Ijarachi (do'kon egasi):
- Yangi buyurtma kelganda xabar.
- Buyurtmani botdan qabul qilish yoki bekor qilish (tugmalar). Faqat o'z do'koni buyurtmasi, ruxsat tekshiriladi.
- Akciya kanalga chiqdimi yoki rad etildimi, xabar.
- Kunlik sotuv raqamlari (analitika keyin, OPEN #16 bilan birga).

**Holat (0.7.0):** tayyor: 4 til, telefon tasdiqlash, katalog, `/search`, savat, buyurtma berish, buyurtmalar ro'yxati, holat xabari. 0.8.0 da qo'shildi: ijarachiga yangi buyurtma xabari, akciyani kanalga tasdiqlash (`/promos`), admin bilan aloqa (`SupportMessage`), webhook (`BOT_MODE`). 0.9.0 da qo'shildi: ijarachi buyurtmani qabul/bekor qiladi, xaridor holat xabarlarini o'chiradi, `/news`, kunlik hisobot (09:00, kechagi kun; `/report` bugungi), yuborilmagan xabar ogohlantirishi (har 10 daqiqada). Kod: `bot_staff.py`, `reports.py`.

Kod: `bot.py` (handlerlar), `bot_catalog.py` va `bot_shopping.py` (ekranlar, Telegramsiz testlanadi), `bot_texts.py` (4 tildagi matnlar).

**Ustuvorlik (27-dekabr uchun):**
- **Majburiy:** telefon tasdiqlash, buyurtma holati xabari, ijarachiga yangi buyurtma xabari, akciya tasdiqlash tugmalari, kanal posti.
- **Kerak:** katalog tugmalari, `/search`, savatni ko'rish, `/orders`, xabar yoqish/o'chirish.
- **Keyin:** aloqa (admin chat, OPEN #27 A), kunlik hisobotlar, kanalga yangilik buyrug'i, buyurtmani botdan qabul qilish.

**Ma'lumot o'zgarishi**

- `Promotion.channel_status`: `none` / `pending` / `approved` / `rejected` / `posted`. (`channel_sent_at` bor.)
- `Notification` (qurildi, 0003): `status` (pending / sent / failed), `order`, `attempts`, `next_attempt_at`, `last_error`. Qabul qiluvchi `user.telegram_id` dan olinadi. Manba baza, navbatga faqat ID; 3 marta qayta urinish (1, 5, 15 daqiqa); beat har daqiqada qolib ketganlarni qayta navbatga qo'yadi.
- Markaz adminlari tasdiqlash uchun o'z `telegram_id` ini bog'lagan bo'lishi kerak (role `admin`).

**Xavfsizlik:** webhook so'rovlari `secret_token` bilan tekshiriladi. Bot tokeni va Redis paroli faqat `.env` da. Telegram ID faqat xaridor botni o'zi bog'laganda saqlanadi (rozilik).

## 8. Ochiq masalalar (arxitektura)

- **Xarita kutubxonasi:** hal bo'ldi, `react-zoom-pan-pinch` (OPEN #19).
- **Admin tasdiq rejimi:** hal bo'ldi, ma'lumot darhol chiqadi. Kod ikkala rejimni qo'llaydi, lekin ishlatilmaydi (OPEN #13).
- **Telegram bot: polling yoki webhook:** ochiq. Lokal va demo uchun polling (`runbot`). Serverda webhook ko'rib chiqiladi, domen bor va Caddy tanlangan. Qaror buyurtmachi/dasturchi bilan keyin.
- **Chizma `zone_id` tekshiruvi:** do'kon saqlanganda, `zone_id` shu qavat SVG sida borligi tekshiriladi (`chizma_talablari.md` 7-bo'lim). Stage 4 da.
- **Mahsulot xabarlari tillari:** hal bo'ldi, uz-lat va ru majburiy, uz-cyr va en ixtiyoriy (OPEN #26).

## 10. Video va fikrlar (0.10.0)

- `Video`: `mall`, `shop` yoki `item` dan aynan bittasi (baza qoidasi); `file` (MP4, 50 MB) yoki `url` (YouTube, Instagram) dan bittasi.
- `Commentary`: muallif, nishon (xuddi shunday bittasi), matn, ixtiyoriy `rating` 1–5, `reply`, `is_hidden`. Bir muallif bir nishonga bitta reyting qo'yadi (baza qoidasi).
- Endpointlar: `items/{id}/`, `mall/comments/`, `shops/{slug}/comments/`, `items/{id}/comments/`, `comments/{id}/`. Kod: `comment_views.py`.
