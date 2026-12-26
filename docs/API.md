# Savdo markazi API hujjati

Bu fayl `scripts/api_docs.py` tomonidan yaratiladi: javob misollari ishlab turgan lokal serverdan olingan (2026-12-26). Qo‘lda tahrirlamang.

## Umumiy

- Asosiy manzil: `http://localhost:8000/api/v1` (server domeni hali o‘rnatilmagan).
- Format: JSON. Narxlar butun so‘mda.
- Kirish: `Authorization: Bearer <access>`. Access token xotirada saqlanadi, refresh token `httpOnly` cookie’da.
- **Tasdiqlangan xaridor:** Telegram bot yoki email orqali tasdiqlangan hisob. Savat va buyurtma faqat ularga.
- Cheklov: kirmagan so‘rovlar 300/daqiqa; kirish, ro‘yxat, tasdiqlash, parol so‘rovlari 10/daqiqa; fikr yozish 5/daqiqa (429).
- Ro‘yxatlar: `count`, `next`, `previous`, `results` (20 tadan).

## Xato kodlari

| Kod | Ma’nosi |
|---|---|
| 400 | Ma’lumot noto‘g‘ri |
| 401 | Token yo‘q yoki yaroqsiz |
| 403 | Ruxsat yo‘q (tasdiqlanmagan yoki sarlavha yetishmaydi) |
| 404 | Topilmadi |
| 429 | So‘rovlar juda ko‘p |

## Sinov natijasi

**76 / 76** holat kutilgandek.

| Endpoint | Holat | Kutilgan | Olingan | Natija |
|---|---|---|---|---|
| `GET /health/` | server va baza ishlayapti | 200 | 200 | ✅ |
| `GET /mall/` | markaz ma’lumoti | 200 | 200 | ✅ |
| `GET /categories/` | ro‘yxat | 200 | 200 | ✅ |
| `GET /floors/` | ro‘yxat | 200 | 200 | ✅ |
| `GET /shops/` | ro‘yxat | 200 | 200 | ✅ |
| `GET /shops/` | qidiruv: mahsulot nomi bo‘yicha | 200 | 200 | ✅ |
| `GET /shops/` | qidiruv Demo Texno ni topdi | True | True | ✅ |
| `GET /shops/` | kategoriya va qavat filtri | 200 | 200 | ✅ |
| `GET /shops/` | tanlangan do‘konlar | 200 | 200 | ✅ |
| `GET /shops/` | qavat son emas | 400 | 400 | ✅ |
| `GET /shops/` | mavjud bo‘lmagan sahifa | 404 | 404 | ✅ |
| `GET /shops/{slug}/` | bitta do‘kon | 200 | 200 | ✅ |
| `GET /shops/{slug}/` | do‘kon yo‘q | 404 | 404 | ✅ |
| `GET /news/` | markaz yangiliklari | 200 | 200 | ✅ |
| `GET /promotions/` | faol aksiyalar | 200 | 200 | ✅ |
| `GET /instagram/` | markaz postlari | 200 | 200 | ✅ |
| `POST /auth/register/` | telefon noto‘g‘ri | 400 | 400 | ✅ |
| `POST /auth/register/` | parol juda qisqa | 400 | 400 | ✅ |
| `POST /auth/register/` | yangi xaridor | 201 | 201 | ✅ |
| `POST /auth/register/` | telefon band | 400 | 400 | ✅ |
| `POST /auth/login/` | parol xato | 400 | 400 | ✅ |
| `POST /auth/login/` | to‘g‘ri parol | 200 | 200 | ✅ |
| `GET /auth/me/` | tokensiz | 401 | 401 | ✅ |
| `GET /auth/me/` | soxta token | 401 | 401 | ✅ |
| `GET /auth/me/` | o‘z profili | 200 | 200 | ✅ |
| `GET /cart/` | tasdiqlanmagan xaridor | 403 | 403 | ✅ |
| `POST /auth/refresh/` | maxsus sarlavhasiz | 403 | 403 | ✅ |
| `POST /auth/refresh/` | cookie bilan | 200 | 200 | ✅ |
| `POST /auth/telegram/link/` | tokensiz | 401 | 401 | ✅ |
| `POST /auth/telegram/link/` | havola olish | 200 | 200 | ✅ |
| `POST /auth/email/verify/request/` | xat yuborish | 200 | 200 | ✅ |
| `POST /auth/email/verify/confirm/` | xato token | 400 | 400 | ✅ |
| `POST /auth/email/verify/confirm/` | xatdagi havola | 200 | 200 | ✅ |
| `GET /cart/` | bo‘sh savat | 200 | 200 | ✅ |
| `POST /cart/checkout/code/` | bo‘sh savat | 400 | 400 | ✅ |
| `POST /auth/telegram/verify/` | xato kod | 400 | 400 | ✅ |
| `POST /cart/items/` | mahsulot qo‘shish | 201 | 201 | ✅ |
| `POST /cart/items/` | miqdor 0 | 400 | 400 | ✅ |
| `POST /cart/items/` | ombordagidan ko‘p | 400 | 400 | ✅ |
| `POST /cart/items/` | mahsulot yo‘q | 404 | 404 | ✅ |
| `GET /cart/` | savatni ko‘rish | 200 | 200 | ✅ |
| `PATCH /cart/items/{item_id}/` | miqdorni o‘zgartirish | 200 | 200 | ✅ |
| `PATCH /cart/items/{item_id}/` | son emas | 400 | 400 | ✅ |
| `DELETE /cart/items/{item_id}/` | o‘chirish | 200 | 200 | ✅ |
| `DELETE /cart/items/{item_id}/` | savatda yo‘q | 404 | 404 | ✅ |
| `POST /cart/checkout/` | kodsiz | 400 | 400 | ✅ |
| `POST /cart/checkout/code/` | kod yuborish | 200 | 200 | ✅ |
| `POST /cart/checkout/` | buyurtma berish | 201 | 201 | ✅ |
| `GET /orders/` | o‘z buyurtmalari | 200 | 200 | ✅ |
| `GET /orders/{id}/` | bitta buyurtma | 200 | 200 | ✅ |
| `GET /orders/{id}/` | mavjud emas | 404 | 404 | ✅ |
| `PATCH /auth/me/` | ismni o‘zgartirish | 200 | 200 | ✅ |
| `GET /items/{id}/` | bitta mahsulot | 200 | 200 | ✅ |
| `GET /items/{id}/` | mahsulot yo‘q | 404 | 404 | ✅ |
| `POST /mall/comments/` | tokensiz | 401 | 401 | ✅ |
| `POST /mall/comments/` | markazga fikr | 201 | 201 | ✅ |
| `POST /shops/{slug}/comments/` | yakunlanmagan buyurtma bilan yulduz | 400 | 400 | ✅ |
| `POST /shops/{slug}/comments/` | do‘konga fikr | 201 | 201 | ✅ |
| `POST /items/{id}/comments/` | mahsulotga fikr | 201 | 201 | ✅ |
| `GET /mall/comments/` | ro‘yxat | 200 | 200 | ✅ |
| `GET /shops/{slug}/comments/` | ro‘yxat | 200 | 200 | ✅ |
| `GET /items/{id}/comments/` | ro‘yxat | 200 | 200 | ✅ |
| `PATCH /comments/{id}/` | o‘z fikrini o‘zgartirish | 200 | 200 | ✅ |
| `DELETE /comments/{id}/` | o‘chirish | 204 | 204 | ✅ |
| `DELETE /comments/{id}/` | o‘chirish | 204 | 204 | ✅ |
| `DELETE /comments/{id}/` | o‘chirish | 204 | 204 | ✅ |
| `DELETE /comments/{id}/` | mavjud emas | 404 | 404 | ✅ |
| `GET /orders/{id}/` | birovning buyurtmasi | 404 | 404 | ✅ |
| `POST /auth/password/reset/` | email mavjud emas (javob bir xil) | 200 | 200 | ✅ |
| `POST /auth/password/reset/` | tasdiqlangan email | 200 | 200 | ✅ |
| `POST /auth/password/reset/confirm/` | xato token | 400 | 400 | ✅ |
| `POST /auth/password/reset/confirm/` | yangi parol | 200 | 200 | ✅ |
| `POST /auth/password/reset/telegram/` | Telegram bog‘lanmagan telefon (javob bir xil) | 200 | 200 | ✅ |
| `POST /auth/password/reset/telegram/confirm/` | xato kod | 400 | 400 | ✅ |
| `POST /auth/logout/` | chiqish | 200 | 200 | ✅ |
| `POST /auth/refresh/` | chiqqandan keyin | 401 | 401 | ✅ |

## Tizim

### Holat tekshiruvi

`GET /health/` · Kim: Hamma

Server va baza ishlayotganini bildiradi. Baza javob bermasa 503.

Javob `200`:
```json
{
  "status": "ok",
  "version": "0.18.0",
  "database": "ok"
}
```

## Katalog

### Savdo markazi

`GET /mall/` · Kim: Hamma

Markazning nomi, manzili va ish vaqti.

Parametrlar: `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

Javob `200`:
```json
{
  "name": "Demo savdo markazi",
  "address": "Toshkent, demo manzil",
  "phone": "991538445",
  "opens_at": "09:00:00",
  "closes_at": "21:00:00",
  "latitude": null,
  "longitude": null,
  "website": "",
  "instagram": "",
  "photos": [],
  "videos": [],
  "rating": {
    "average": null,
    "count": 0
  }
}
```

### Kategoriyalar

`GET /categories/` · Kim: Hamma

Do‘konlarni filtrlash uchun kategoriyalar.

Parametrlar: `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

Javob `200`:
```json
[
  {
    "id": "77224838-4811-4b2b-9c8c-70cf03c22531",
    "slug": "clothing",
    "name": "Kiyim"
  },
  "…"
]
```

### Qavatlar

`GET /floors/` · Kim: Hamma

Faqat nashr qilingan qavatlar. `spaces` — bo‘sh do‘kon joylari: status `for_rent`, `opening_soon` yoki `repair`.

Parametrlar: `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

Javob `200`:
```json
[
  {
    "id": "805ee336-5f69-4061-944a-b295515ce271",
    "number": 0,
    "name": "Birinchi qavat",
    "description": "DEMO: kiyim va poyabzal",
    "map_svg": "http://127.0.0.1:8000/media/floors/maps/qavat-1_s3jPa7Q.svg",
    "photos": [],
    "spaces": [
      {
        "zone_id": "shop-oziq-10",
        "status": "for_rent",
        "area_m2": 45,
        "phone": "+998901234567"
      },
      "…"
    ]
  },
  "…"
]
```

### Do‘konlar va qidiruv

`GET /shops/` · Kim: Hamma

Sahifada 20 tadan.

Parametrlar: `q` qidiruv matni (do‘kon va mahsulot nomi); `lang_only=true` faqat tanlangan tilda qidirish; `category` slug; `floor` qavat raqami; `featured=true` tanlangan do‘konlar; `page`; `page_size` (sukut 20, ko‘pi bilan 100); `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

Javob `200`:
```json
{
  "count": 12,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": "ba0a3ea6-f975-44d7-8235-2eba96cf58e6",
      "slug": "demo-bolajon",
      "name": "Demo Bolajon",
      "category": {
        "id": "c9c41ad7-daae-4b38-aef5-842081f9a599",
        "slug": "demo-kids",
        "name": "Bolalar uchun"
      },
      "floor": {
        "id": "02fedfc8-6245-491b-bfdb-51192d1af564",
        "number": 2,
        "name": "3-qavat"
      },
      "photo": null,
      "phone": "",
      "telegram": "",
      "instagram": "",
      "website": "",
      "opens_at": "10:00:00",
      "closes_at": "22:00:00",
      "zone_id": "shop-oyin-01",
      "is_featured": false
    },
    "…"
  ]
}
```

### Do‘kon sahifasi

`GET /shops/{slug}/` · Kim: Hamma

Do‘kon, uning mahsulotlari va postlari.

Parametrlar: `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

Javob `200`:
```json
{
  "id": "2a25315d-392c-49b6-a606-b53e37dec4cb",
  "slug": "demo-moda",
  "name": "Демо Мода",
  "category": {
    "id": "fa837702-b929-4233-bf34-f38ce97b735b",
    "slug": "demo-clothes",
    "name": "Одежда"
  },
  "floor": {
    "id": "805ee336-5f69-4061-944a-b295515ce271",
    "number": 0,
    "name": "Первый этаж"
  },
  "photo": null,
  "phone": "",
  "telegram": "",
  "instagram": "",
  "website": "",
  "opens_at": "10:00:00",
  "closes_at": "22:00:00",
  "zone_id": "shop-oziq-05",
  "is_featured": false,
  "description": "Мужская и женская одежда",
  "photos": [],
  "items": [
    {
      "id": "4e39b9b6-83c3-444f-9181-75ef8f897ce7",
      "kind": "product",
      "name": "Женское платье",
      "price_type": "fixed",
      "price": 320000,
      "is_available": true,
      "sellable_quantity": 6,
      "image": null
    },
    "…"
  ],
  "promotions": [],
  "instagram_posts": [],
  "videos": [],
  "rating": {
    "average": null,
    "count": 0
  }
}
```

### Bitta mahsulot

`GET /items/{id}/` · Kim: Hamma

Narxi, do‘koni, videolari va reytingi.

Parametrlar: `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

Javob `200`:
```json
{
  "id": "4e39b9b6-83c3-444f-9181-75ef8f897ce7",
  "kind": "product",
  "name": "Женское платье",
  "price_type": "fixed",
  "price": 320000,
  "is_available": true,
  "sellable_quantity": 6,
  "image": null,
  "shop": {
    "id": "2a25315d-392c-49b6-a606-b53e37dec4cb",
    "slug": "demo-moda",
    "name": "Демо Мода"
  },
  "videos": [],
  "rating": {
    "average": null,
    "count": 0
  }
}
```

### Savdo markazi yangiliklari

`GET /news/` · Kim: Hamma

Yangisi birinchi, 20 tadan.

Parametrlar: `page`; `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

Javob `200`:
```json
{
  "count": 0,
  "next": null,
  "previous": null,
  "results": []
}
```

### Aksiyalar

`GET /promotions/` · Kim: Hamma

Faqat hozir amal qilayotgan aksiyalar, yangisi birinchi.

Parametrlar: `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

Javob `200`:
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": "a7eee84a-4dc4-42b2-9be4-ae1106ebca99",
      "title": "DEMO yozgi chegirma",
      "discount_percent": 20,
      "banner": "http://127.0.0.1:8000/media/promotions/banners/Screenshot_From_2026-12-24_00-…",
      "starts_at": "2026-12-01T00:00:00+05:00",
      "ends_at": "2027-01-31T23:59:00+05:00",
      "shop": {
        "id": "ae0b2c37-6940-46df-a9fc-c0c705388a50",
        "slug": "demo-clothing-shop",
        "name": "DEMO Kiyim do'koni"
      }
    }
  ]
}
```

### Instagram postlari

`GET /instagram/` · Kim: Hamma

Markazning o‘z postlari; `scope=all` da do‘konlarniki ham (ko‘pi bilan 12 ta). Har birida `title`, `cover`, `shop`.

Parametrlar: `scope=all`; `kind=video`; `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

Javob `200`:
```json
[
  {
    "id": "896cbbd3-2ca4-46ad-b4b8-3bb0589250bd",
    "url": "<maxfiy>",
    "kind": "video",
    "title": "DEMO yozgi chegirma",
    "cover": "http://127.0.0.1:8000/media/instagram/covers/savdo1.jpg",
    "shop": null
  },
  "…"
]
```

## Fikrlar

### Markaz haqidagi fikrlar

`GET /mall/comments/` · Kim: Hamma

Yangisi birinchi, 20 tadan.

Parametrlar: `page`; `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

Javob `200`:
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": "31681869-63fa-409f-804e-ac961c0bb226",
      "author": "Sinov",
      "rating": 5,
      "text": "Toza va qulay",
      "is_buyer": false,
      "is_mine": false,
      "reply": "",
      "replied_at": null,
      "created_at": "2026-12-26T02:24:20.901714+05:00",
      "updated_at": "2026-12-26T02:24:20.901733+05:00"
    }
  ]
}
```

### Markaz haqida fikr yozish

`POST /mall/comments/` · Kim: Tasdiqlangan xaridor (Bearer token)

`text` (1000 belgigacha), `rating` 1–5 ixtiyoriy (bir marta). 5 so‘rov/daqiqa.

Parametrlar: `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

So‘rov:
```json
{
  "text": "Toza va qulay",
  "rating": 5
}
```

Javob `201`:
```json
{
  "id": "31681869-63fa-409f-804e-ac961c0bb226",
  "author": "Sinov",
  "rating": 5,
  "text": "Toza va qulay",
  "is_buyer": false,
  "is_mine": true,
  "reply": "",
  "replied_at": null,
  "created_at": "2026-12-26T02:24:20.901714+05:00",
  "updated_at": "2026-12-26T02:24:20.901733+05:00"
}
```

### Do‘kon haqidagi fikrlar

`GET /shops/{slug}/comments/` · Kim: Hamma

Yangisi birinchi, 20 tadan.

Parametrlar: `page`; `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

Javob `200`:
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": "71ec6aaa-860d-4b41-bbb0-bd40929b44d0",
      "author": "Sinov",
      "rating": null,
      "text": "Tanlov katta",
      "is_buyer": false,
      "is_mine": false,
      "reply": "",
      "replied_at": null,
      "created_at": "2026-12-26T02:24:20.975352+05:00",
      "updated_at": "2026-12-26T02:24:20.975372+05:00"
    }
  ]
}
```

### Do‘kon haqida fikr yozish

`POST /shops/{slug}/comments/` · Kim: Tasdiqlangan xaridor (Bearer token)

`text`; `rating` faqat buyurtmasi yakunlangan xaridorga, bir marta.

Parametrlar: `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

So‘rov:
```json
{
  "text": "Tanlov katta"
}
```

Javob `201`:
```json
{
  "id": "71ec6aaa-860d-4b41-bbb0-bd40929b44d0",
  "author": "Sinov",
  "rating": null,
  "text": "Tanlov katta",
  "is_buyer": false,
  "is_mine": true,
  "reply": "",
  "replied_at": null,
  "created_at": "2026-12-26T02:24:20.975352+05:00",
  "updated_at": "2026-12-26T02:24:20.975372+05:00"
}
```

### Mahsulot haqidagi fikrlar

`GET /items/{id}/comments/` · Kim: Hamma

Yangisi birinchi, 20 tadan.

Parametrlar: `page`; `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

Javob `200`:
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": "5a6a8f59-3cd0-4e80-bb5f-4d52dd51014e",
      "author": "Sinov",
      "rating": null,
      "text": "Sifati yaxshi",
      "is_buyer": false,
      "is_mine": false,
      "reply": "",
      "replied_at": null,
      "created_at": "2026-12-26T02:24:21.018542+05:00",
      "updated_at": "2026-12-26T02:24:21.018569+05:00"
    }
  ]
}
```

### Mahsulot haqida fikr yozish

`POST /items/{id}/comments/` · Kim: Tasdiqlangan xaridor (Bearer token)

`text`; `rating` faqat shu mahsulotni olgan xaridorga, bir marta.

Parametrlar: `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

So‘rov:
```json
{
  "text": "Sifati yaxshi"
}
```

Javob `201`:
```json
{
  "id": "5a6a8f59-3cd0-4e80-bb5f-4d52dd51014e",
  "author": "Sinov",
  "rating": null,
  "text": "Sifati yaxshi",
  "is_buyer": false,
  "is_mine": true,
  "reply": "",
  "replied_at": null,
  "created_at": "2026-12-26T02:24:21.018542+05:00",
  "updated_at": "2026-12-26T02:24:21.018569+05:00"
}
```

### O‘z fikrini o‘zgartirish

`PATCH /comments/{id}/` · Kim: Tasdiqlangan xaridor (Bearer token)

Matn o‘zgarsa do‘kon javobi o‘chadi. Yashirilgan fikr o‘zgartirilmaydi.

Parametrlar: `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

So‘rov:
```json
{
  "text": "Juda qulay"
}
```

Javob `200`:
```json
{
  "id": "31681869-63fa-409f-804e-ac961c0bb226",
  "author": "Sinov",
  "rating": 5,
  "text": "Juda qulay",
  "is_buyer": false,
  "is_mine": true,
  "reply": "",
  "replied_at": null,
  "created_at": "2026-12-26T02:24:20.901714+05:00",
  "updated_at": "2026-12-26T02:24:21.201601+05:00"
}
```

### O‘z fikrini o‘chirish

`DELETE /comments/{id}/` · Kim: Tasdiqlangan xaridor (Bearer token)

Javob tanasi yo‘q (204).

Javob `204`:
```json
""
```

## Hisob

### Ismni o‘zgartirish

`PATCH /auth/me/` · Kim: Kirgan foydalanuvchi (Bearer token)

`name` (50 belgigacha): fikr yonida ko‘rinadi.

So‘rov:
```json
{
  "name": "Sinov"
}
```

Javob `200`:
```json
{
  "id": "5968cdce-d09e-4eaa-a0cb-55088868710c",
  "name": "Sinov",
  "phone": "+998000203490",
  "email": "api-test-203490@example.com",
  "role": "customer",
  "phone_verified": false,
  "email_verified": true,
  "telegram_linked": false,
  "can_buy": true
}
```

### Ro‘yxatdan o‘tish

`POST /auth/register/` · Kim: Hamma

Xaridor hisobi yaratadi. `phone` va `password` (kamida 8 belgi) majburiy, `email` ixtiyoriy. Refresh token `httpOnly` cookie’da keladi. 10 so‘rov/daqiqa.

So‘rov:
```json
{
  "phone": "+998000203490",
  "password": "<maxfiy>",
  "email": "api-test-203490@example.com"
}
```

Javob `201`:
```json
{
  "id": "5968cdce-d09e-4eaa-a0cb-55088868710c",
  "name": "",
  "phone": "+998000203490",
  "email": "api-test-203490@example.com",
  "role": "customer",
  "phone_verified": false,
  "email_verified": false,
  "telegram_linked": false,
  "can_buy": false,
  "access": "<maxfiy>"
}
```

### Kirish

`POST /auth/login/` · Kim: Hamma

Xato bo‘lsa sabab ochiq aytilmaydi. 10 so‘rov/daqiqa.

So‘rov:
```json
{
  "phone": "+998000203490",
  "password": "<maxfiy>"
}
```

Javob `200`:
```json
{
  "id": "5968cdce-d09e-4eaa-a0cb-55088868710c",
  "name": "",
  "phone": "+998000203490",
  "email": "api-test-203490@example.com",
  "role": "customer",
  "phone_verified": false,
  "email_verified": false,
  "telegram_linked": false,
  "can_buy": false,
  "access": "<maxfiy>"
}
```

### Tokenni yangilash

`POST /auth/refresh/` · Kim: Refresh cookie

`X-Requested-With` sarlavhasi majburiy. Refresh token har safar almashadi.

Javob `200`:
```json
{
  "access": "<maxfiy>"
}
```

### Chiqish

`POST /auth/logout/` · Kim: Refresh cookie

Refresh token bekor qilinadi.

Javob `200`:
```json
{
  "detail": "logged out"
}
```

### Mening profilim

`GET /auth/me/` · Kim: Kirgan foydalanuvchi (Bearer token)

Kim kirgani va nima tasdiqlangani.

Javob `200`:
```json
{
  "id": "5968cdce-d09e-4eaa-a0cb-55088868710c",
  "name": "",
  "phone": "+998000203490",
  "email": "api-test-203490@example.com",
  "role": "customer",
  "phone_verified": false,
  "email_verified": false,
  "telegram_linked": false,
  "can_buy": false
}
```

## Tasdiqlash

### Telegram havolasi

`POST /auth/telegram/link/` · Kim: Kirgan foydalanuvchi (Bearer token)

Bir martalik bot havolasi, 15 daqiqa amal qiladi.

Javob `200`:
```json
{
  "url": "<maxfiy>",
  "expires_at": "2026-12-25T21:39:19.558265Z"
}
```

### Telefonni kod bilan tasdiqlash

`POST /auth/telegram/verify/` · Kim: Kirgan foydalanuvchi (Bearer token)

Botga kontakt yuborilgach bot bergan 6 xonali `code`. 5 daqiqa, 5 urinish.

So‘rov:
```json
{
  "code": "<maxfiy>"
}
```

Javob `400`:
```json
{
  "detail": "The code is wrong or expired."
}
```

### Parolni Telegram orqali tiklash

`POST /auth/password/reset/telegram/` · Kim: Hamma

`phone`. Javob har doim bir xil.

So‘rov:
```json
{
  "phone": "+998000203490"
}
```

Javob `200`:
```json
{
  "detail": "If this phone is verified, a code was sent to Telegram."
}
```

### Telegram kodi bilan yangi parol

`POST /auth/password/reset/telegram/confirm/` · Kim: Hamma

`phone`, `code`, `password`.

Parametrlar: Kod botdan ham olinadi: `https://t.me/<bot>?start=reset`. Parol o‘zgarsa eski sessiyalar tugaydi. `email_unverified: true` bo‘lsa, email qayta tasdiqlanishi kerak.

So‘rov:
```json
{
  "phone": "+998000203490",
  "code": "<maxfiy>",
  "password": "<maxfiy>"
}
```

Javob `400`:
```json
{
  "detail": "The code is wrong or expired."
}
```

### Email xatini yuborish

`POST /auth/email/verify/request/` · Kim: Kirgan foydalanuvchi (Bearer token)

Hisobdagi emailga havola yuboradi.

Javob `200`:
```json
{
  "detail": "If the email is not confirmed yet, a link was sent."
}
```

### Emailni tasdiqlash

`POST /auth/email/verify/confirm/` · Kim: Hamma

Xatdagi `uid` va `token`.

So‘rov:
```json
{
  "uid": "<maxfiy>",
  "token": "<maxfiy>"
}
```

Javob `200`:
```json
{
  "id": "5968cdce-d09e-4eaa-a0cb-55088868710c",
  "name": "",
  "phone": "+998000203490",
  "email": "api-test-203490@example.com",
  "role": "customer",
  "phone_verified": false,
  "email_verified": true,
  "telegram_linked": false,
  "can_buy": true
}
```

### Parolni tiklash so‘rovi

`POST /auth/password/reset/` · Kim: Hamma

Javob har doim bir xil (email bor-yo‘qligi oshkor bo‘lmaydi).

So‘rov:
```json
{
  "email": "api-test-203490@example.com"
}
```

Javob `200`:
```json
{
  "detail": "If this email is verified, a link was sent."
}
```

### Yangi parol o‘rnatish

`POST /auth/password/reset/confirm/` · Kim: Hamma

`uid`, `token`, `password`.

So‘rov:
```json
{
  "uid": "<maxfiy>",
  "token": "<maxfiy>",
  "password": "<maxfiy>"
}
```

Javob `200`:
```json
{
  "detail": "Password changed. Log in with the new password."
}
```

## Savat

### Savatni ko‘rish

`GET /cart/` · Kim: Tasdiqlangan xaridor (Bearer token)

Do‘konlar bo‘yicha guruhlangan.

Parametrlar: `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

Javob `200`:
```json
{
  "shops": [
    {
      "shop": {
        "id": "2a25315d-392c-49b6-a606-b53e37dec4cb",
        "slug": "demo-moda",
        "name": "Demo Moda"
      },
      "lines": [
        {
          "id": "27ac2585-2331-4345-9e2e-126eceab10db",
          "item_id": "4e39b9b6-83c3-444f-9181-75ef8f897ce7",
          "name": "Ayollar ko'ylagi",
          "image": null,
          "kind": "product",
          "price_type": "fixed",
          "unit_price": 320000,
          "quantity": 2,
          "line_total": 640000,
          "problem": null
        }
      ],
      "subtotal": 640000,
      "has_unpriced": false
    }
  ],
  "total": 640000,
  "has_unpriced": false
}
```

### Savatga qo‘shish

`POST /cart/items/` · Kim: Tasdiqlangan xaridor (Bearer token)

`item` (UUID), `quantity` 1–999. Mavjud qator miqdori almashtiriladi.

Parametrlar: `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

So‘rov:
```json
{
  "item": "4e39b9b6-83c3-444f-9181-75ef8f897ce7",
  "quantity": 2
}
```

Javob `201`:
```json
{
  "shops": [
    {
      "shop": {
        "id": "2a25315d-392c-49b6-a606-b53e37dec4cb",
        "slug": "demo-moda",
        "name": "Demo Moda"
      },
      "lines": [
        {
          "id": "27ac2585-2331-4345-9e2e-126eceab10db",
          "item_id": "4e39b9b6-83c3-444f-9181-75ef8f897ce7",
          "name": "Ayollar ko'ylagi",
          "image": null,
          "kind": "product",
          "price_type": "fixed",
          "unit_price": 320000,
          "quantity": 2,
          "line_total": 640000,
          "problem": null
        }
      ],
      "subtotal": 640000,
      "has_unpriced": false
    }
  ],
  "total": 640000,
  "has_unpriced": false
}
```

### Miqdorni o‘zgartirish

`PATCH /cart/items/{item_id}/` · Kim: Tasdiqlangan xaridor (Bearer token)

`quantity`; 0 bo‘lsa qator o‘chadi.

Parametrlar: `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

So‘rov:
```json
{
  "quantity": 3
}
```

Javob `200`:
```json
{
  "shops": [
    {
      "shop": {
        "id": "2a25315d-392c-49b6-a606-b53e37dec4cb",
        "slug": "demo-moda",
        "name": "Demo Moda"
      },
      "lines": [
        {
          "id": "27ac2585-2331-4345-9e2e-126eceab10db",
          "item_id": "4e39b9b6-83c3-444f-9181-75ef8f897ce7",
          "name": "Ayollar ko'ylagi",
          "image": null,
          "kind": "product",
          "price_type": "fixed",
          "unit_price": 320000,
          "quantity": 3,
          "line_total": 960000,
          "problem": null
        }
      ],
      "subtotal": 960000,
      "has_unpriced": false
    }
  ],
  "total": 960000,
  "has_unpriced": false
}
```

### Savatdan o‘chirish

`DELETE /cart/items/{item_id}/` · Kim: Tasdiqlangan xaridor (Bearer token)

Parametrlar: `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

Javob `200`:
```json
{
  "shops": [],
  "total": 0,
  "has_unpriced": false
}
```

## Buyurtma

### Buyurtma kodini yuborish

`POST /cart/checkout/code/` · Kim: Tasdiqlangan xaridor (Bearer token)

Telegram’ga, u bog‘lanmagan bo‘lsa emailga. Qayta so‘rash 60 soniyadan keyin.

Javob `200`:
```json
{
  "channel": "email"
}
```

### Buyurtma berish

`POST /cart/checkout/` · Kim: Tasdiqlangan xaridor (Bearer token)

`code` majburiy. Har bir do‘kon uchun alohida buyurtma. Bitta qator yaroqsiz bo‘lsa, hech biri yaratilmaydi. To‘lov yo‘q.

Parametrlar: `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

So‘rov:
```json
{
  "code": "<maxfiy>"
}
```

Javob `201`:
```json
[
  {
    "id": "20566894-8000-4cbd-956b-9060c778cd37",
    "number": "M4455B25B",
    "shop": {
      "id": "2a25315d-392c-49b6-a606-b53e37dec4cb",
      "name": "Demo Moda",
      "slug": "demo-moda",
      "floor": {
        "id": "805ee336-5f69-4061-944a-b295515ce271",
        "number": 0,
        "name": "Birinchi qavat"
      },
      "zone_id": "shop-oziq-05"
    },
    "status": "new",
    "total": 320000,
    "has_unpriced_items": false,
    "created_at": "2026-12-25T21:24:20.636058Z",
    "lines": [
      {
        "item_id": "4e39b9b6-83c3-444f-9181-75ef8f897ce7",
        "name": "Ayollar ko'ylagi",
        "image": null,
        "quantity": 1,
        "unit_price": 320000,
        "price_type": "fixed"
      }
    ]
  }
]
```

### Buyurtmalarim

`GET /orders/` · Kim: Tasdiqlangan xaridor (Bearer token)

Parametrlar: `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

Javob `200`:
```json
[
  {
    "id": "20566894-8000-4cbd-956b-9060c778cd37",
    "number": "M4455B25B",
    "shop": {
      "id": "2a25315d-392c-49b6-a606-b53e37dec4cb",
      "name": "Демо Мода",
      "slug": "demo-moda",
      "floor": {
        "id": "805ee336-5f69-4061-944a-b295515ce271",
        "number": 0,
        "name": "Первый этаж"
      },
      "zone_id": "shop-oziq-05"
    },
    "status": "new",
    "total": 320000,
    "has_unpriced_items": false,
    "created_at": "2026-12-25T21:24:20.636058Z",
    "lines": [
      {
        "item_id": "4e39b9b6-83c3-444f-9181-75ef8f897ce7",
        "name": "Женское платье",
        "image": null,
        "quantity": 1,
        "unit_price": 320000,
        "price_type": "fixed"
      }
    ]
  }
]
```

### Bitta buyurtma

`GET /orders/{id}/` · Kim: Tasdiqlangan xaridor (Bearer token)

Faqat o‘ziniki; birovniki 404.

Parametrlar: `lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`

Javob `200`:
```json
{
  "id": "20566894-8000-4cbd-956b-9060c778cd37",
  "number": "M4455B25B",
  "shop": {
    "id": "2a25315d-392c-49b6-a606-b53e37dec4cb",
    "name": "Demo Moda",
    "slug": "demo-moda",
    "floor": {
      "id": "805ee336-5f69-4061-944a-b295515ce271",
      "number": 0,
      "name": "Birinchi qavat"
    },
    "zone_id": "shop-oziq-05"
  },
  "status": "new",
  "total": 320000,
  "has_unpriced_items": false,
  "created_at": "2026-12-25T21:24:20.636058Z",
  "lines": [
    {
      "item_id": "4e39b9b6-83c3-444f-9181-75ef8f897ce7",
      "name": "Ayollar ko'ylagi",
      "image": null,
      "quantity": 1,
      "unit_price": 320000,
      "price_type": "fixed"
    }
  ]
}
```
