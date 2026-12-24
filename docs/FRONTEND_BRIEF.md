# Frontend topshirig'i (alohida sessiya uchun)

Sana: 2026-12-24. Muddat: 2026-12-27. Backend va bot boshqa sessiyada yoziladi.

## Chegara

- Faqat `src/frontend/` ichida ishlang. Backend, bot, `docker-compose.yml` ga tegmang.
- Alohida worktree va branch: `git worktree add ../mall-frontend -b feat/frontend`.
- `AGENTS.md` qoidalari amal qiladi (jurnal, o'rganish logi, tushuntirish).
- API yetmasa yoki xato bo'lsa, o'zingiz o'zgartirmang: dasturchiga "backend uchun so'rov" deb yozing.
- Umumiy fayllarda (`CHANGELOG.md`, `TODOS.md`, `ai-log/`) faqat o'zingizning qatorlaringizni qo'shing, mavjudini o'zgartirmang.
- Kod yozishdan oldin tushunarsiz joylarni so'rang. Dizaynni boshlashdan oldin manbasini kelishing.

## Boshlang'ich nuqta

O'chirilgan eski frontend: `/home/ilyos/frontend-backup-2026-12-22.tar.gz` (React + Vite + TypeScript, `node_modules` siz).
Undan tiklash mumkin, lekin u **eskirgan**: buyurtma kodsiz beriladi va Telegram kodi sahifasi yo'q.

## Backendni ishga tushirish

Asosiy loyiha papkasida: `docker compose up -d`, keyin `docker compose exec web python manage.py seed_demo`.

- Swagger: http://localhost:8000/api/v1/docs/
- Kelishuv hujjati: `docs/openapi.yaml` (29 operatsiya). Misollar: `docs/API.md`.
- Sayt manzili `http://localhost:5173` (CORS shunga ochiq).
- `VITE_API_URL=http://localhost:8000/api/v1`. **`127.0.0.1` emas, `localhost`** ishlating, aks holda refresh cookie yuborilmaydi.
- `VITE_` o'zgaruvchilariga hech qanday kalit yoki parol yozmang.

## Kirish (JWT)

- `register` va `login` javobida `access` keladi. Uni faqat xotirada saqlang (`localStorage` emas).
- So'rov: `Authorization: Bearer <access>`.
- Refresh token `httpOnly` cookie'da. Auth so'rovlarida `credentials: 'include'`.
- `POST /auth/refresh/` ga `X-Requested-With` sarlavhasi majburiy. 401 bo'lsa bir marta refresh qilib, so'rovni takrorlang.
- `can_buy: false` bo'lsa savat yopiq (403): tasdiqlash sahifasiga yo'naltiring.

## Sahifalar

Bot shu manzillarni ochadi (deep link), ularni o'zgartirmang. Hammasi `?lang=uz-lat|uz-cyr|ru|en` ni qabul qiladi.

| Manzil | Nima | API |
|---|---|---|
| `/` | bosh sahifa: aksiyalar, kategoriyalar, postlar | `promotions/`, `news/`, `categories/`, `instagram/`, `mall/` |
| `/shops` | ro'yxat, qidiruv, filtr (`?q=&category=&floor=`) | `shops/`, `floors/`, `categories/` |
| `/shops/:slug` | do'kon, mahsulotlar, savatga qo'shish | `shops/{slug}/`, `cart/items/` |
| `/register` | ro'yxatdan o'tish va Telegram bilan tasdiqlash | quyida |
| `/login` | telefon va parol | `auth/login/` |
| `/reset` | parolni tiklash (Telegram yoki email) | `auth/password/reset/...` |
| `/cart` | savat, miqdorni o'zgartirish, buyurtma | `cart/`, `cart/checkout/...` |
| `/orders` | buyurtmalar | `orders/`, `orders/{id}/` |

## Ro'yxatdan o'tish oqimi

1. `POST /auth/register/` `{phone, password, email?}`.
2. `POST /auth/telegram/link/` → `url`. "Botni ochish" tugmasi shu havolani ochadi (15 daqiqa amal qiladi).
3. Foydalanuvchi botda **Start** bosib, kontaktini yuboradi; bot 6 xonali kod beradi.
4. Saytda kod kiritiladi: `POST /auth/telegram/verify/` `{code}` (5 daqiqa, 5 urinish).
5. Telegram'i yo'qlar uchun: `auth/email/verify/request/` va `/verify-email?uid=&token=` sahifasi.

## Buyurtma oqimi

1. `POST /cart/checkout/code/` → `{channel: "telegram" | "email"}`. Qayta so'rash 60 soniyadan keyin (429).
2. `POST /cart/checkout/` `{code}`. 400 da `detail` yo matn (kod xato), yo ro'yxat (savatdagi muammolar).

## Parolni Telegram orqali tiklash

`auth/password/reset/telegram/` `{phone}`, keyin `.../confirm/` `{phone, code, password}`.
Javob telefon bor-yo'qligini oshkor qilmaydi, sayt ham oshkor qilmasin.

## Tekshirib oling

- Narx butun so'mda; `price_type`: `fixed`, `from` ("...dan"), `ask` ("do'kondan so'rang", narx `null`).
- `shops/`, `promotions/` sahifalangan (`results`), qolgan ro'yxatlar oddiy massiv.
- Savat do'konlar bo'yicha guruhlangan; qatordagi `problem` ni ko'rsating.
- Auth so'rovlari daqiqasiga 10 ta: 429 da foydalanuvchiga kutishni ayting.
- Xato matnlari hozircha inglizcha: saytda o'zingiz tarjima qiling.

## Video va fikrlar (backend 0.10.0, 2026-12-25)

- `GET items/{id}/` mahsulot sahifasi; `mall/`, `shops/{slug}/` javobida `videos` va `rating` bor. `videos[]`: `file` (MP4, `<video>`) yoki `url` (tashqi havola).
- Fikrlar: `GET/POST mall/comments/`, `shops/{slug}/comments/`, `items/{id}/comments/`; `PATCH/DELETE comments/{id}/`. To'liq shakl: `docs/openapi.yaml`.
- Yozish faqat tasdiqlangan foydalanuvchiga; yulduz 400 qaytarsa, `rating` xabarini ko'rsating. Matnni HTML sifatida chiqarmang.
- Ism: ro'yxatdan o'tishda `name` (ixtiyoriy) yoki `PATCH auth/me/`.

## Markaz va do'kon ajratildi (backend 0.11.0, 2026-12-25)

- `is_pinned` va `?pinned=true` olib tashlandi: bosh sahifada `promotions/` ning birinchilarini oling (yangisi birinchi).
- Yangi: `GET news/` (markaz yangiliklari), `mall/` javobida `photos[]`.
