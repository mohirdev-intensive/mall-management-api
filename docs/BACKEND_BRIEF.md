# Backend topshirig'i: D dizayni uchun o'zgarishlar (alohida sessiya uchun)

Sana: 2026-12-25. Sabab: yakuniy dizayn D uchun API yetarli emas.
Dizayn: https://www.figma.com/design/pYO1gIj8yiKTB5j2qH5cH2 (dasturchi hali tasdiqlamagan).

Ikki qism: A — Instagram videolari, B — dizayn uchun yana 4 ta o'zgarish (dasturchi 2026-12-25 da tasdiqladi).
Tavsiya etilgan tartib: B1, B2, A, B3, B4.

# A. Instagram videolari

> **Bajarildi (0.14.0, 2026-12-25).** Frontend uchun tavsif: `docs/FRONTEND_BRIEF.md`, 11-bo'lim. B qismi hali qilinmagan.

## Hozir nima bor

- `InstagramPost` modeli: `mall` yoki `shop` (bittasi), `url`, `kind` (`post`/`video`), `order`, `is_published`.
- `GET /api/v1/instagram/`: faqat savdo markazi postlari, `{id, url, kind}`.
- `GET /api/v1/shops/{slug}/`: `instagram_posts` ichida do'kon postlari, shu 3 maydon.
- Admin: `/admin/` da hammasi, `/tenant/` da do'kon egasi o'z postlarini yuritadi.

## Nima qilish kerak

### 1. Model (`core/models.py`, `InstagramPost`)

- `cover`: `ImageField(upload_to='instagram/covers/', blank=True)`, muqova rasmi.
- `title_uz_lat`, `title_uz_cyr`, `title_ru`, `title_en`: `CharField(max_length=120, blank=True)`.
- `url` uchun tekshiruv: faqat `https://www.instagram.com/...` yoki `https://instagram.com/...`.
  Havolani do'kon egasi kiritadi va u saytda ochiladi, shuning uchun boshqa domen o'tmasin.
- Migration: yangi fayl (mavjud migration'larni o'zgartirmang). Eski yozuvlar bo'sh qiymat bilan qoladi.
- `cover` hajmini cheklang (taklif: 5 MB).

### 2. API

Ikkala joyda ham javob shakli:

```json
{
  "id": "uuid",
  "url": "https://www.instagram.com/reel/...",
  "kind": "video",
  "title": "Qishki kolleksiya",
  "cover": "http://localhost:8000/media/instagram/covers/x.jpg",
  "shop": {"id": "uuid", "slug": "moda-house", "name": "Moda House"}
}
```

- `title`: `?lang=` bo'yicha, bo'sh bo'lsa uz-lat, u ham bo'sh bo'lsa `""`.
- `cover`: to'liq manzil yoki `null`.
- `shop`: savdo markazi posti uchun `null`.
- `GET /instagram/?scope=all`: markaz va do'kon postlari birga, `order`, keyin yangisi birinchi, ko'pi bilan 12 ta.
  Do'kon postlari faqat sayt ko'rsatadigan do'konlardan (faol, nashr qilingan, qavati nashr qilingan).
- `scope` siz javob avvalgidek faqat markaz postlari (eski mijozlar buzilmaydi).
- `?kind=video`: faqat videolar.
- Do'kon sahifasida faqat `is_published=True` postlar chiqishini tekshiring
  (2026-12-25 da tuzatildi, 0.13.0; testi `test_catalog_api.py` da).

### 3. Admin va demo

- `/admin/` va `/tenant/` formalarida yangi maydonlar. Do'kon egasi faqat o'z do'koni postini ko'radi.
- `seed_demo`: bir nechta video (muqovasiz ham bo'lsin).

### 4. Testlar

- Sukut bo'yicha do'kon posti qaytmaydi, `scope=all` da qaytadi.
- Nashr qilinmagan post va yopiq do'kon posti hech qayerda chiqmaydi.
- `title` tilga qarab, fallback bilan.
- Instagram bo'lmagan havola rad etiladi.

### 5. Hujjatlar (`AGENTS.md` bo'yicha shu qadamda)

`core/api_schema.py`, `docs/openapi.yaml`, `scripts/api_docs.py` → `docs/API.md`, `CHANGELOG.md`.

## Sayt tomoni (ma'lumot uchun)

Video o'zi boshlanmaydi: muqova va ▶ tugmasi, bosilganda Instagram ochiladi.
`cover` `null` bo'lsa neytral fon ko'rsatiladi.

# B. Dizayn uchun boshqa o'zgarishlar

**Bajarildi: B1–B4 (0.17.0, 2026-12-26).**

Har biri alohida kichik qadam: test, keyin hujjatlar (A qismidagi 5-band), keyin commit.
Hammasi qo'shimcha: mavjud maydonlar o'zgarmaydi, eski mijozlar buzilmaydi.

## B1. Mahsulot rasmi

- `Item.image`: `ImageField(upload_to='items/', blank=True)`, hajmi cheklangan (taklif: 5 MB). Yangi migration.
- `/admin/` va `/tenant/` mahsulot formasida yuklash. Do'kon egasi faqat o'z mahsulotiga.
- Javoblarga `image` (to'liq manzil yoki `null`):
  - `shops/{slug}/` → `items[]` va `items/{id}/` (ikkalasi `ItemSerializer` dan);
  - savat qatori (`_line_json`);
  - buyurtma qatori (`_order_json`), shu bilan birga `item_id`.
- Buyurtma qatorida rasm mahsulotning **hozirgi** rasmi (nom va narxdan farqli, nusxalanmaydi).
  Mahsulot o'chirilgan bo'lsa `item_id` va `image` `null`.
- `seed_demo`: bir qismi rasmli, bir qismi rasmsiz.
- Testlar: uch javobda ham `image`; rasmsiz va o'chirilgan mahsulot; katta yoki rasm bo'lmagan fayl rad etiladi.

## B2. `shops/` uchun `page_size`

- Faqat `GET /api/v1/shops/` ga: `?page_size=`, sukut 20, ko'pi bilan 100.
- Xarita `?floor=…&page_size=100` bilan bitta so'rovda qavatni oladi. 100 dan ko'p bo'lsa `next` bo'yicha davom etadi.
- Testlar: sukut 20 ta; `page_size` ishlaydi; 100 dan katta qiymat 100 ga tushadi.

## B3. Tanlangan do'konlar

- `Shop.is_featured`: `BooleanField(default=False)`. Yangi migration.
- Faqat `/admin/` da o'zgaradi. Do'kon egasi `/tenant/` da o'zini tanlangan qila olmaydi.
- `GET /api/v1/shops/?featured=true`; ro'yxat javobiga `is_featured`. Yopiq do'konlar baribir chiqmaydi.
- Testlar: filtr; tenant formasida maydon yo'q.

## B4. Buyurtmada do'kon manzili

- `_order_json` dagi `shop`: `{id, name, slug, floor: {id, number, name}, zone_id}`.
  `floor` shakli `shops/` javobidagi bilan bir xil, `?lang=` bo'yicha.
- Do'kon saytda ko'rinmasa (nofaol, qoralama yoki qavati yopiq) `slug`, `floor`, `zone_id` `null`,
  chunki havola 404 beradi. `id` va `name` qoladi.
- `orders/` ro'yxatida ortiqcha so'rov bo'lmasin: `select_related('shop__floor')`.
- Testlar: ko'rinadigan va yopiq do'kon; boshqa foydalanuvchi buyurtmani ko'rmaydi (mavjud test).
