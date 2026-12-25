# Frontend topshirig'i (alohida sessiya uchun)

Yangilangan: 2026-12-25 (backend 0.14.0). Muddat: 2026-12-27.
Bu hujjat frontend sessiyasi uchun **kirish nuqtasi**. Kod yozishdan oldin to'liq o'qing.

| Hujjat | Nima uchun |
|---|---|
| `docs/FRONTEND_BRIEF.md` (shu fayl) | qoidalar, sahifalar, oqimlar, xarita, tuzoqlar |
| `docs/API.md` | har bir endpoint: haqiqiy so'rov va javob misollari |
| `docs/openapi.yaml` | aniq sxema (TypeScript turlarini shundan oling) |
| `docs/postman_collection.json` | qo'lda sinash |
| `docs/PRD.md` | nima uchun va kim uchun |
| `docs/maps/`, `docs/chizma_talablari.md` | qavat chizmalari va ularning qoidalari |

Hujjat va kod farq qilsa, kod to'g'ri: dasturchiga ayting.

## 1. Chegara

- Faqat `src/frontend/` ichida ishlang. Backend, bot, `docker-compose.yml` ga tegmang.
- Alohida worktree va branch: `git worktree add ../mall-frontend -b feat/frontend`.
- `AGENTS.md` qoidalari amal qiladi (jurnal, o'rganish logi, tushuntirish).
- API yetmasa yoki xato bo'lsa, o'zingiz o'zgartirmang: dasturchiga "backend uchun so'rov" deb yozing.
- Umumiy fayllarda (`CHANGELOG.md`, `TODOS.md`, `ai-log/`) faqat o'zingizning qatorlaringizni qo'shing.
- Sayt faqat mehmon va xaridor uchun. Markaz admini `/admin/`, ijarachi `/tenant/` (Django) ishlatadi. Ularga kirishda 0.14.0 dan 2FA bor
  (`docs/ADMIN_GUIDE.md`); saytdagi xaridor API'siga ta'sir qilmaydi, frontendda o'zgarish kerak emas.

## 2. Boshlang'ich nuqta va dizayn

- Eski frontend: `/home/ilyos/frontend-backup-2026-12-22.tar.gz` (React 19, Vite, TypeScript, react-router,
  react-zoom-pan-pinch; `node_modules` siz). Ichida `src/frontend/`: sahifalar, `lib/api.ts`, `i18n.ts`, `FloorMap.tsx`.
- U **eskirgan**: buyurtma kodsiz beriladi, Telegram kodi sahifasi, parol tiklash, fikrlar, videolar, yangiliklar yo'q.
  Uning `.env.example` faylida `VITE_API_BASE_URL=http://localhost:8000` (`/api/v1` siz): tiklasangiz, shu nomni saqlang.
- Dizayn: yakuniy variant D, https://www.figma.com/design/pYO1gIj8yiKTB5j2qH5cH2 .
  **Boshlashdan oldin dasturchidan shu dizayn tasdiqlanganini so'rang.**
- Moslashuvchanlik majburiy: 360 px telefondan kompyutergacha (PRD F11).

## 3. Ishga tushirish

Asosiy loyiha papkasida (`mall-management-api`):

```bash
docker compose up -d
docker compose exec web python manage.py seed_demo
python3 scripts/upload_floor_maps.py      # 5 ta chizma va Zone ID (mall admin login so'raydi)
```

Mall admin akkaunti yo'q bo'lsa: `docker compose exec web python manage.py createsuperuser`.

- Swagger: http://localhost:8000/api/v1/docs/
- Sayt manzili `http://localhost:5173`. CORS `.env` dagi `DJANGO_CORS_ALLOWED_ORIGINS` ga bog'liq.
- API manzili: `http://localhost:8000`. **`127.0.0.1` emas, `localhost`**, aks holda refresh cookie yuborilmaydi.
- `VITE_` o'zgaruvchilari brauzerga chiqadi: ularga kalit yoki parol yozmang.

### Demo ma'lumot faqat test uchun

Qaysi qavatda qanday do'kon borligi, qavatlar soni (5), nomlar, kategoriyalar, chizmalar va `zone_id` lar
**faqat lokal test uchun**. Serverga boshqa ma'lumot kiritiladi. Shuning uchun:

- Qavatlar, kategoriyalar va do'konlarni kodga yozmang: hammasini API'dan oling.
- Qavat soni, do'kon soni va `zone_id` shakliga (`shop-oziq-01` kabi) tayanmang.
- Bo'sh qavat, do'konsiz zona, `zone_id` siz do'kon va chizmasiz qavat (`map_svg: null`) holatlarini chizing.
- API manzili faqat muhit o'zgaruvchisidan olinsin.

## 4. Umumiy qoidalar

- Hamma yo'l `/api/v1/` bilan boshlanadi va `/` bilan tugaydi.
- Tillar: `?lang=uz-lat|uz-cyr|ru|en` (standart `uz-lat`). Interfeys matnlari 4 tilda saytning o'zida.
- Xato matnlari inglizcha: saytda o'zingiz tarjima qiling. Shakl: `{"detail": "..."}` yoki `{"maydon": ["..."]}`;
  checkout'da `detail` ro'yxat bo'lishi ham mumkin.
- Sahifalangan (`{count, next, previous, results}`, 20 tadan, `?page=`): `shops/`, `promotions/`, `news/`, fikrlar.
  Qolgan ro'yxatlar (`categories/`, `floors/`, `instagram/`, `orders/`) oddiy massiv.
- Cheklov (429): auth 10/daqiqa, fikr yozish 5/daqiqa, mehmon jami 300/daqiqa.
- Narx butun so'mda. `price_type`: `fixed`, `from` ("...dan"), `ask` ("do'kondan so'rang", narx `null`).
- Rasm, video va chizma manzillari to'liq URL bo'lib keladi. `null` yoki bo'sh massivni ham chizing.

## 5. Kirish (JWT)

- `register` va `login` javobi: `{id, name, phone, email, role, phone_verified, email_verified,
  telegram_linked, can_buy, access}`. `access` ni faqat xotirada saqlang (`localStorage` emas), 15 daqiqa amal qiladi.
- So'rov: `Authorization: Bearer <access>`.
- Refresh token `httpOnly` cookie'da (14 kun). `auth/` so'rovlarida `credentials: 'include'`.
- `POST auth/refresh/` ga `X-Requested-With` sarlavhasi majburiy; javob `{access}`.
  401 bo'lsa bir marta refresh qilib so'rovni takrorlang. Sahifa ochilganda ham bir marta refresh qiling.
- Refresh har safar almashadi: bir vaqtda ikkita refresh yubormang (bittasi 401 oladi).
- `POST auth/logout/`; `GET auth/me/`; `PATCH auth/me/` `{name}`.
- `can_buy: false` bo'lsa savat, buyurtma va fikr yozish yopiq (403): tasdiqlash sahifasiga yo'naltiring.

## 6. Sahifalar

Bot va emaillar shu manzillarni ochadi, ularni o'zgartirmang. Hammasi `?lang=` ni qabul qiladi.

| Manzil | Nima | API |
|---|---|---|
| `/` | aksiyalar, yangiliklar, kategoriyalar, markaz ma'lumoti, rasm/video, Instagram | `promotions/`, `news/`, `categories/`, `mall/`, `instagram/?scope=all` |
| `/shops` | ro'yxat, qidiruv, filtr (`?q=&category=<slug>&floor=<number>`) | `shops/`, `floors/`, `categories/` |
| `/shops/:slug` | do'kon, mahsulotlar, fikrlar, savatga qo'shish | `shops/{slug}/`, `shops/{slug}/comments/`, `cart/items/` |
| `/items/:id` | bitta mahsulot | `items/{id}/`, `items/{id}/comments/` |
| `/map` | qavat xaritasi (7-bo'lim) | `floors/`, `shops/?floor=` |
| `/register`, `/login` | ro'yxatdan o'tish, kirish | `auth/...` |
| `/verify-email?uid=&token=` | emailni tasdiqlash (email havolasi) | `auth/email/verify/confirm/` `{uid, token}` |
| `/reset` | parolni tiklash: Telegram yoki email | `auth/password/reset/...` |
| `/reset-password?uid=&token=` | yangi parol (email havolasi) | `auth/password/reset/confirm/` `{uid, token, password}` |
| `/cart` | savatni tahrirlash va buyurtma | `cart/`, `cart/checkout/...` |
| `/orders` | buyurtmalar | `orders/`, `orders/{id}/` |

Email havolasi sahifasi ochilishi bilan tasdiqlamasin: foydalanuvchi tugmani bossin (AGENTS.md §7).

## 6a. Bot orqali parol tiklash (0.18.0)

- Havola: `https://t.me/<VITE_TELEGRAM_BOT_USERNAME>?start=reset` (kirish va `/reset` sahifalarida).
- Botdagi xabar `/reset?step=code` ga yuboradi: telefon, kod, yangi parol formasi; kod so'ralmaydi.
- Yuborish: `POST auth/password/reset/telegram/confirm/` `{phone, code, password}`.

## 7. Xarita

- 0.17.0 maydonlari: mahsulot, savat va buyurtma qatorida `image` (yoki `null`); `shops/?page_size=100&featured=true`,
  `is_featured`; buyurtmada `shop.{slug, floor, zone_id}` (do'kon yopiq bo'lsa `null`) va `lines[].item_id`.

- `GET floors/` → `[{id, number, name, description, map_svg, photos, spaces}]`. 1-qavat `number: 0`, 5-qavat `number: 4`.
  Ekranda `name` ni ko'rsating, `number` faqat filtr uchun.
- `spaces` (bo'sh joylar): `[{zone_id, status, area_m2, phone}]`; `status`: `for_rent`, `opening_soon`, `repair`;
  `area_m2` son yoki `null`; `phone` bo'sh satr bo'lishi mumkin.
- `GET shops/?floor=<number>` → har do'konda `slug` va `zone_id` (20 tadan sahifalangan: `next` bo'yicha hammasini oling).
- SVG'ni `fetch` qiling, DOMPurify bilan tozalab sahifaga qo'ying. `<img>` ichida do'konlar bosilmaydi.
- `id == zone_id` bo'lgan shakl do'kon: ajratib ko'rsating, bosilganda `/shops/:slug`.
  Do'koni yo'q `shop-...` shakllari bosilmasin. `zone_id` bo'sh bo'lishi mumkin.
- **Tuzoq:** raqam yozuvi, eshik va jihozlar do'kon shaklining ustida turadi va bosishni to'sib qo'yadi.
  Shuning uchun hamma narsani bosilmaydigan qiling, keyin `zone_id` ga mos shakllarga `is-shop` klassini qo'shing:

```css
.floor-map svg * { pointer-events: none; }
.floor-map svg .is-shop { pointer-events: auto; cursor: pointer; }
```

- Shakl va do'kon bog'lanishi faqat `zone_id` ro'yxati bo'yicha: `id` nomidan ma'no chiqarmang.
- Telefonda zoom va surish: `react-zoom-pan-pinch`. Eski `FloorMap.tsx` ni asos qilib oling.
- `docs/maps/izometriya.svg` faqat dizayn namunasi, unda bosiladigan `id` yo'q.
- Yo'nalish (marshrut) ko'rsatish API'da yo'q.

## 8. Ro'yxatdan o'tish

1. `POST auth/register/` `{phone, password, email?, name?}` (telefon `+998901234567`, parol kamida 8 belgi).
2. `POST auth/telegram/link/` → `{url, expires_at}`. "Botni ochish" tugmasi (15 daqiqa). 503: bot sozlanmagan.
3. Foydalanuvchi botda **Start** bosib kontaktini yuboradi; bot 6 xonali kod beradi.
4. `POST auth/telegram/verify/` `{code}` (5 daqiqa, 5 urinish).
5. Telegram'i yo'qlar: `POST auth/email/verify/request/`, keyin email havolasi. Lokalda xat
   `docker compose logs web` da chiqadi.

## 9. Savat va buyurtma

Faqat tasdiqlangan xaridor (`can_buy`). Foydalanuvchi savatni to'liq tahrirlay oladi.

| Amal | So'rov | Izoh |
|---|---|---|
| Ko'rish | `GET cart/` | `{shops: [{shop, lines, subtotal, has_unpriced}], total, has_unpriced}` |
| Qo'shish | `POST cart/items/` `{item, quantity}` | 201. Miqdorni **qo'shmaydi, o'rniga yozadi** |
| Miqdor | `PATCH cart/items/{item_id}/` `{quantity}` | 0 bo'lsa o'chadi, ko'pi 999 |
| O'chirish | `DELETE cart/items/{item_id}/` | yangi savat qaytadi |

- Qator: `{id, item_id, name, kind, price_type, unit_price, quantity, line_total, problem}`.
  `PATCH` va `DELETE` da **`item_id`** ishlatiladi, `id` emas.
- "Savatga qo'shish" bosilganda mahsulot savatda bo'lsa, yangi miqdor = eski + 1.
- `problem` bo'sh bo'lmasa (tugagan, do'kon yopilgan), qatorda ko'rsating va o'chirishni taklif qiling.
- "Savatni tozalash" endpointi yo'q: qatorlar bittadan o'chiriladi.
- `has_unpriced: true` bo'lsa jami summa to'liq emasligini yozing.

Buyurtma:

1. `POST cart/checkout/code/` → `{channel: "telegram" | "email"}`. Qayta so'rash 60 soniyadan keyin (429).
2. `POST cart/checkout/` `{code}` → 201, do'konlar soniga qarab bir nechta buyurtma. Savat bo'shaydi.
   Bitta qator yaroqsiz bo'lsa 400 va hech qaysi buyurtma yaratilmaydi. To'lov yo'q.
- Holatlar: `new`, `accepted`, `ready`, `done`, `cancelled`. Xaridor buyurtmani o'zgartira olmaydi.

## 10. Parolni tiklash

- Telegram: `auth/password/reset/telegram/` `{phone}`, keyin `.../telegram/confirm/` `{phone, code, password}`.
- Email: `auth/password/reset/` `{email}`, keyin `/reset-password` sahifasi.
- Javob telefon yoki email bor-yo'qligini oshkor qilmaydi, sayt ham oshkor qilmasin.

## 11. Videolar, fikrlar, yangiliklar

- `mall/`, `shops/{slug}/`, `items/{id}/` javobida `videos[]` va `rating: {average, count}`.
  Video: `file` (MP4, `<video>`) yoki `url` (tashqi havola).
- Fikrlar: `GET/POST mall/comments/`, `shops/{slug}/comments/`, `items/{id}/comments/`
  `{text, rating?}` (matn 1000 belgigacha, yulduz 1–5); `PATCH/DELETE comments/{id}/` faqat o'ziniki (`is_mine`).
- Do'kon va mahsulotga yulduz faqat tugagan buyurtmasi borlarga: 400 dagi `rating` xabarini ko'rsating.
- Do'kon javobi `reply`, xaridor belgisi `is_buyer`. Matnni hech qachon HTML sifatida chiqarmang.
- `shops/{slug}/` dagi `instagram_posts` da faqat nashr qilingan postlar (0.13.0 da tuzatildi).

### Instagram (0.14.0)

- Post shakli (`instagram/` va `shops/{slug}/` dagi `instagram_posts`):
  `{id, url, kind: "post"|"video", title, cover, shop}`.
- `title` `?lang=` bo'yicha, bo'sh bo'lsa uz-lat, u ham yo'q bo'lsa `""`: bo'sh sarlavhani chizmang.
- `cover`: to'liq manzil yoki `null` (`null` bo'lsa neytral fon). `shop`: `{id, slug, name}`, markaz posti uchun `null`.
- `instagram/`: sukut bo'yicha markaz postlari. Bosh sahifa uchun `instagram/?scope=all&kind=video`
  (markaz va do'konlar birga, ko'pi bilan 12 ta).
- Video o'zi boshlanmaydi: muqova va ▶ tugmasi, bosilganda `url` yangi oynada (`rel="noopener"`).
- Demo videolarda muqova yo'q va havolalar haqiqiy emas (`seed_demo`).

## 12. Ish tartibi (2 kun)

1. Skelet, API klient, til, auth (register, Telegram, login, refresh).
2. `/shops`, `/shops/:slug`, `/items/:id`.
3. `/cart`, checkout, `/orders`.
4. `/map`.
5. `/` bosh sahifa, fikrlar, parol tiklash, email sahifalari.
6. Netlify'ga deploy (`docs/DEPLOY.md`; dasturchi ruxsatisiz deploy qilmang).

Har bosqich tayyor bo'lishi uchun: `npm run build` xatosiz, brauzerda lokal API bilan bosib ko'rilgan,
360 px da buzilmagan, 4 tilda ochiladi, yuklanish va xato holati bor.

## 13. Ma'lum kamchiliklar

- Demo do'konlar qavat mazmuniga mos emas; 2-, 4- va 5-qavatda do'kon yo'q (test ma'lumoti, 3-bo'lim).
- Production'da `media/` hali berilmaydi (`docs/DEPLOY.md`): chizma va rasmlar serverda ochilmaydi.
