<h1 align="center">Savdo markazi portali</h1>

<p align="center">
  Onlayn portal: xaridor savdo markazidagi do'konni topadi, ijarachi o'z do'konini o'zi yuritadi.<br>
  <sub>Versiya 0.20.0 · Django · React · PostgreSQL · aiogram</sub>
</p>

<p align="center"><b>Holat:</b> 0.20.0: backend API, Telegram bot va sayt lokal kompyuterda ishlaydi. Hali serverga chiqarilmagan, jonli havola 1.0.0 dan keyin.</p>

---

# 1-qism: mahsulot

## Muammo

Savdo markazida yuzlab do'kon bor, lekin xaridor kerakli do'konni topish uchun qavatlarda aylanadi. Ijarachi o'z do'koni haqida onlayn ma'lumotni yangilay olmaydi, markaz esa ma'lumotni qo'lda tarqatadi.

## Nima qiladi

- **Do'konni topish:** nom, kategoriya (kiyim, poyabzal, kosmetika...) yoki qavat bo'yicha qidiruv. O'zbek (lotin va kirill), rus va ingliz tillarida.
- **Qavat xaritasi:** do'konni tanlasangiz, u qaysi qavatda ekanini xaritada ko'rasiz (telefonda ham).
- **Bo‘sh joylar:** markaz admini ijaraga beriladigan, tez orada ochiladigan va ta’mirdagi joylarni belgilaydi; API ularni qavat bilan birga qaytaradi.
- **Ijarachi kabineti:** ijarachi o'z mahsulot, xizmat va akciyasini kiritadi.
- **Video va fikrlar:** markaz, do‘kon va mahsulot videolari; foydalanuvchi fikri va 1–5 yulduz; alohida mahsulot sahifasi (saytda ko'rinadi).
- **Sayt:** do'konlar, mahsulot, qavat xaritasi, aksiyalar, ro'yxatdan o'tish, savat va buyurtma; 4 tilda, telefonga moslashgan.
- **Rollar:** markaz admini faqat markaz uchun ishlaydi; do'konni faqat o'z ijarachisi yuritadi.
- **Telegram bot:** 4 tilda katalog, qidiruv, savat, buyurtma va buyurtma holati haqida xabar; admin bilan aloqa; ijarachiga yangi buyurtma xabari; ijarachi aksiyani kanalga yuboradi, buyurtmani qabul/bekor qiladi va kunlik hisobot oladi; admin uchun yangilik va ogohlantirish.
- **Parolni tiklash:** xaridor botga o‘z raqamini yuborib kod oladi; tasdiqlangan email orqali ham tiklanadi.

Analitika va to'lov keyingi bosqichda.

---

# 2-qism: muhandislar uchun

## Holat

Hozir: 4-bosqich (Build). Hujjatlar:
- `docs/PRD.md`: nima va nega
- `docs/RESEARCH.md`: manbalar va tanlovlar
- `docs/ARCHITECTURE.md`: arxitektura
- `docs/STAGES.md`: 0.1.0 dan 1.0.0 gacha bosqichlar
- `docs/decisions.md`: qarorlar tarixi
- `docs/OPEN_QUESTIONS.md`: javob kutilayotgan savollar

## Stack

Backend: Python 3.12, Django 5.2 LTS, Django REST Framework, PostgreSQL 18, Docker (gunicorn). Frontend: React, TypeScript, Vite. Telegram bot: aiogram. Qarorlar: `docs/decisions.md` (2026-12-20 va 2026-12-21).

Joylashuv: backend `src/backend/`, frontend `src/frontend/`. Joylashtirish: frontend Netlify da, backend DigitalOcean serverida Docker bilan (`docs/ARCHITECTURE.md` 7-bo'lim).

## Ishga tushirish

Kerak: Docker (Compose bilan) va Node.js 22+ (frontend uchun).

```bash
# 1. Sirlar: shablonlar nusxalanadi va to'ldiriladi (git ga tushmaydi)
cp .env.example src/backend/.env                # DJANGO_SECRET_KEY, POSTGRES_* ni to'ldiring
cp src/frontend/.env.example src/frontend/.env

# 2. Backend + PostgreSQL (Docker, repo ildizida)
docker compose up --build
#   API:   http://localhost:8000/api/v1/health/
#   Admin: http://localhost:8000/admin/

# 3. Frontend (boshqa terminalda)
cd src/frontend
npm ci
npm run dev                                      # http://localhost:5173
```

Tekshirish: `http://localhost:5173` da bosh sahifa ochiladi (`127.0.0.1` emas, `localhost`). Do'konlar ko'rinishi uchun pastdagi demo ma'lumotni yuklang. Sayt haqida: [src/frontend/README.md](src/frontend/README.md).

Backend faqat Docker orqali ishlatiladi. Sabab: `docs/decisions.md` (2026-12-21).

**Demo ma'lumot va API hujjati** (`docker compose up -d` dan keyin):

```bash
docker compose exec web python manage.py seed_demo   # 10 do'kon, 200 mahsulot/xizmat
python3 scripts/api_docs.py                          # barcha endpoint'larni sinab, hujjatni yangilaydi
```

API hujjati: [docs/API.md](docs/API.md), Postman collection: `docs/postman_collection.json`.
Swagger (interaktiv): http://localhost:8000/api/v1/docs/, OpenAPI fayli: `docs/openapi.yaml`.

Admin foydalanuvchi: `docker compose exec web python manage.py createsuperuser`, keyin http://localhost:8000/admin/. Birinchi kirishda authenticator ilovasi uchun QR kod chiqadi (2FA). Rollar va funksiyalar: [docs/ADMIN_GUIDE.md](docs/ADMIN_GUIDE.md).

## Talab qilingan sirlar

Kodda parol yoki API kalit bo'lmaydi. Backend sirlari `src/backend/.env` da, frontend sozlamasi `src/frontend/.env` da (`VITE_API_BASE_URL`, ochiq qiymat). Shablonlar: `.env.example` va `src/frontend/.env.example` (qiymatlarsiz). `DJANGO_SECRET_KEY` bo'sh bo'lsa, Django ishga tushmaydi. `POSTGRES_PASSWORD` bo'sh bo'lsa, PostgreSQL konteyneri ishga tushmaydi.
