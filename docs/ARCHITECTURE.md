# Arxitektura

> Faza 3. Asos: `docs/RESEARCH.md` va `docs/decisions.md`. Har bir muhim tanlov `decisions.md` da.
> Holat: 2026-12-20. Bu loyiha 27-dekabrgacha asosiy qism bilan chegaralangan (OPEN_QUESTIONS #15, #17).

## 1. Umumiy ko'rinish

```mermaid
flowchart LR
  Xaridor[Xaridor: telefon/kompyuter] --> Site[Django sayt: shablonlar + SVG xarita]
  Xaridor --> Bot[Telegram bot: aiogram]
  Ijarachi[Ijarachi] --> Kabinet[Kabinet: Django views]
  Admin[Markaz admin] --> AdminPanel[Django admin]
  Site --> DB[(PostgreSQL)]
  Bot --> DB
  Kabinet --> DB
  AdminPanel --> DB
  Telegram[Telegram API] <--> Bot
```

Bitta Django loyiha (API + admin), bitta PostgreSQL. React frontend alohida loyiha, API orqali ishlaydi. Bot alohida jarayon (aiogram), lekin bir xil modellarni o'qiydi.

## 2. Komponentlar

| Komponent | Vazifa | Texnologiya | Qaror |
|---|---|---|---|
| Frontend (sayt) | Bosh sahifa, katalog, qidiruv, do'kon kartochkasi, qavat xaritasi, dizayn | React + TypeScript (Vite), SVG xarita | `decisions.md` 2026-12-21 |
| API | Frontend va bot uchun ma'lumot | Django REST Framework | `decisions.md` 2026-12-21 |
| Kabinet | Ijarachi o'z do'konini kiritadi va tahrirlaydi | Django views + forms, guruh (group) asosida ruxsat | ARCHITECTURE 4-bo'lim |
| Admin | Do'konlar, qavatlar, kategoriyalar, akciyalar, foydalanuvchilar | Django admin (mobilda ham ishlaydi). React admin yo'q | 2026-12-21 |
| Bot | Ro'yxatdan o'tish (telefon tasdiqlash), aloqa, buyurtma va akciya haqida shaxsiy xabar. Katalog va xarid saytda; yangilik kanal orqali (decisions 2026-12-22) | aiogram (Python) | 2026-12-22 |
| Ma'lumot | Barcha ma'lumot | PostgreSQL | 2026-12-20 |
| Xarita | Qavat SVG, do'konni bosish va ajratish | React komponenti, SVG. Kutubxona OPEN_QUESTIONS #19 da | ochiq |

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
| Shop | slug, name_* (4 til), description_* (4 til), floor, zone_id (SVG id), category, phone, telegram, instagram, website, opens_at, closes_at, status (draft/published), is_active, tenants (ManyToMany User) | Do'kon. Soft delete: is_active. Ijarachi faqat o'z do'konini ko'radi |
| Item | shop, kind (product/service), name_uz_lat, name_ru (majburiy), name_uz_cyr, name_en (ixtiyoriy), price_type (fixed/from/ask), price (butun so'm), sellable_quantity (do'kon tasdiqlagan sotuvga tayyor soni, ombor emas), is_available | Decisions 2026-12-22 |
| Promotion | shop, items (ManyToMany), title_* (4 til), discount_percent, banner, starts_at, ends_at, is_pinned, status, channel_sent_at | Muddati o'tsa chiqmaydi (queryset filtri, cron emas) |
| Mall | name_* (4 til), address_* (4 til), phone, opens_at, closes_at, latitude, longitude, website, instagram | Savdo markazi. Odatda bitta qator. Mall instagrami saytda postlarini ko'rsatadi |
| FloorPhoto | floor, image, order | Qavat uchun ko'p rasm |
| ShopPhoto | shop, image, order | Do'kon uchun ko'p rasm, doimiy qo'shiladi |
| InstagramPost | mall yoki shop (bittasi), url, kind (post/video), order, is_published | Instagram post/video havolasi, saytda ko'rsatiladi |
| Notification | user, channel (telegram/email/web), title, body, promotion, status, sent_at | Yuborilgan xabarlar tarixi. Yuborish Stage 6 da |

### 3.1 Marketplace (savat va buyurtma, F14)

| Model | Maydonlar (asosiy) | Izoh |
|---|---|---|
| Cart | user (yoki session), created_at | Bir foydalanuvchi uchun bitta savat |
| CartItem | cart, item (Item), quantity | Bir savatda turli do'konlar mahsuloti bo'lishi mumkin |
| Order | number, user (yoki telefon), status, total, created_at | Bitta buyurtma = bitta do'kon. Savatni checkout qilganda do'konga qarab bir nechta Order yaratiladi |
| OrderItem | order, item, name_snapshot, price_snapshot, quantity | Narx va nom buyurtma paytidagi qiymatda saqlanadi |

**Kengaytirish uchun tayyorlik (keyingi bosqich):** `Order.status` holatlari (new, confirmed, delivered, cancelled) oldindan belgilanadi. To'lov va yetkazib berish uchun alohida interfeys (`PaymentProvider`, `DeliveryProvider`) keyin qo'shiladi, hozir faqat nuqta (hook) sifatida joy qoldiriladi. Bu `decisions.md` 2026-12-21 qaroriga kiradi.

**Qidiruv:** ma'lumot 4 tilda kiritiladi (`name_uz_lat`, `name_uz_cyr`, `name_ru`, `name_en`). Standart qidiruv 4 maydonning hammasida `icontains` bilan ishlaydi. Checkbox bilan faqat tanlangan til bo'yicha qidirish mumkin. Transliteratsiya kutubxonasi kerak emas (`decisions.md` 2026-12-20, 2026-12-22). PostgreSQL ning `pg_trgm` kengaytmasi keyinga qoldiriladi.

## 4. Rollar va ruxsatlar

| Rol | Nima qila oladi | Qanday amalga oshiriladi |
|---|---|---|
| Superadmin | Hammasi | Django superuser |
| Kontent-menejer (markaz) | Qavat, kategoriya, do'konlarni kiritish va tahrirlash | Django group `content_manager` + admin |
| Ijarachi | Faqat o'z do'koni, mahsulot, xizmat, akciya | Group `tenant`; `Shop.owner = request.user` tekshiruvi |
| Analitik | Hisobotlar | Keyingi bosqich (analitika keyin, OPEN #16) |

**Auth:** Django built-in auth (parol). 2FA TZ §7 talabi bo'yicha keyingi bosqichda (dasturchi qarori, 2026-12-21, OPEN_QUESTIONS #22).

## 5. Asosiy oqimlar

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
4. Katalog, xarita va xarid saytda. Yangiliklar Telegram kanali orqali (hammaga ochiq).
Telegram'siz xaridor email orqali tasdiqlanadi.

## 6. Muhim talablar (TZ dan)

- Mobil birinchi (360 px). Xarita telefonda bosiladi.
- HTTPS, rolga asoslangan kirish, kirish ma'lumotlarini tekshirish (Django forms, ORM: SQL injection yo'q).
- Telefon/Telegram ID faqat ijarachi aloqa ma'lumoti sifatida (OPEN #7).
- Maxfiy sozlamalar `.env` da, kodda yo'q (AGENTS.md §7).
- Rate limit: login formasi uchun (AGENTS.md §7: rate limiting). Kutubxona keyin tanlanadi.
- Testlar: qidiruv, ruxsat (ijarachi boshqa do'konni o'zgartira olmaydi), akciya muddati, til.

## 7. Hosting va joylashtirish

Ikki alohida joy (decisions 2026-12-21):

- **Frontend (React):** Netlify. Netlify "Base directory" = `src/frontend`; build `npm run build`, papka `dist`. Netlify da `VITE_API_BASE_URL` = API manzili (ochiq qiymat, sir emas).
- **Backend (Django API + admin) va PostgreSQL:** DigitalOcean serveri, Docker da (`docker-compose.yml`). Ma'lumotlar volume da, sirlar serverdagi env faylda, git da emas.
- **CORS:** `DJANGO_CORS_ALLOWED_ORIGINS` = Netlify sayt manzili. HTTPS da admin uchun `DJANGO_CSRF_TRUSTED_ORIGINS` = API manzili.
- **ASSUMPTION (Stage 1.0.0 da tekshiriladi):** serverda HTTPS (TLS, reverse proxy), domen, zaxira nusxa (backup), rollback. Jonli hosting va narx buyurtmachi bilan kelishiladi (OPEN_QUESTIONS #21).

Demo muddati 27-dekabr. Tanlov 5-fazada (Ship) yakunlanadi, lekin deploy 7-bosqichda (Stage 1.0.0) qilinadi.

## 8. Ochiq masalalar (arxitektura)

- Xarita: react-svg-pan-zoom yoki oddiy SVG (OPEN #19).
- Telegram bot: webhook yoki polling (ASSUMPTION: polling, sodda; deploy paytida qayta ko'rib chiqiladi).
- Admin tasdiq rejimi (OPEN #13, sozlama tayyor).
