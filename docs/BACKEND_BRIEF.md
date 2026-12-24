# Backend topshirig'i: Instagram videolari (alohida sessiya uchun)

Sana: 2026-12-25. Sabab: yakuniy dizayn D dagi video bloklari uchun API yetarli emas.
Dizayn: https://www.figma.com/design/pYO1gIj8yiKTB5j2qH5cH2 (dasturchi hali tasdiqlamagan).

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
  (hozir `prefetch_related('instagram_posts')` filtrsiz, nashr qilinmagan post ham ko'rinadi).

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
