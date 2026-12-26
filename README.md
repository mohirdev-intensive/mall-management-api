<h1 align="center">Savdo markazi portali</h1>

<p align="center">
  Xaridor kerakli do'kon va mahsulotni topadi va buyurtma beradi, ijarachi o'z do'konini o'zi yuritadi.<br>
  <sub>Versiya 0.21.1 · Sayt va Telegram bot · Django · React · PostgreSQL · aiogram</sub>
</p>

<p align="center"><a href="#1-qism-mahsulot">Mahsulot haqida</a> · <a href="#2-qism-dasturchilar-uchun">Dasturchilar uchun</a></p>

> **Holat:** backend, sayt va Telegram bot lokal kompyuterda ishlaydi. Serverga hali chiqarilmagan, jonli havola yo'q.

---

# 1-qism: mahsulot

## Qaysi muammolar hal qilinadi

| Muammo | Yechim |
|---|---|
| Xaridor kerakli do'konni topish uchun qavatma-qavat yuradi | Nom, kategoriya va qavat bo'yicha qidiruv, interaktiv qavat xaritasi |
| Do'konda nima borligi va narxi oldindan noma'lum | Do'kon sahifasi: mahsulot, xizmat, narx, rasm, video va aksiyalar |
| Ijarachi ma'lumotini o'zi yangilay olmaydi | Ijarachi kabineti: mahsulot, narx, aksiya va buyurtmani o'zi yuritadi |
| Markaz hamma ma'lumotni qo'lda kiritadi va tarqatadi | Vazifalar bo'lingan: markaz binoni, ijarachi savdoni yuritadi |
| Buyurtma qabul qilish telefon va yozishmalarda yo'qoladi | Saytda va botda savat, buyurtma, holati haqida Telegram xabari |
| Mehmonlar tilni tushunmaydi | 4 til: o'zbek (lotin), o'zbek (kirill), rus, ingliz |
| Bo'sh joylarni ijaraga berish haqida ma'lumot yo'q | Xaritada bo'sh, tez ochiladigan va ta'mirdagi joylar belgilanadi |

## Kim nima qila oladi

### Mehmon (ro'yxatdan o'tmagan)
- Do'konlar va mahsulotlarni ko'radi va qidiradi.
- Qavat xaritasida do'kon joyini topadi.
- Aksiyalar, videolar va fikrlarni ko'radi.

### Xaridor
- Telefon raqami va parol bilan ro'yxatdan o'tadi.
- Hisobini Telegram yoki email orqali tasdiqlaydi.
- Savatga soladi va buyurtma beradi. Buyurtma alohida kod bilan tasdiqlanadi, bir nechta do'kondan bo'lsa har biriga alohida buyurtma ochiladi.
- Buyurtmalari tarixi va holatini ko'radi.
- Fikr yozadi va 1–5 yulduz qo'yadi.
- Parolni Telegram bot yoki email orqali tiklaydi.
- Bot orqali markaz administratsiyasiga savol yuboradi.

To'lov onlayn qilinmaydi, do'konda amalga oshiriladi.

### Ijarachi (do'kon egasi), `/tenant/` kabineti
- Do'kon tavsifi, aloqa, ish vaqti, rasm va videolarini yuritadi, do'konni nashr qiladi.
- Mahsulot va xizmat, narx, soni va mavjudligini kiritadi.
- Aksiya yaratadi (darhol saytda chiqadi) va botda uni Telegram kanalga chiqarishni tasdiqlaydi.
- Yangi buyurtma xabarini botda oladi, qabul qiladi yoki bekor qiladi.
- `/report` bilan kunlik hisobot oladi.
- Fikrlarga javob yozadi, nomaqbul fikrga shikoyat qiladi.
- Faqat o'z do'konini ko'radi.

### Markaz admini, `/admin/` paneli
- Markaz ma'lumoti, rasmlari va yangiliklarini yuritadi.
- Qavatlar va SVG xaritalarni yuklaydi, bo'sh joylarni belgilaydi.
- Do'kon ochadi, ijarachi hisobini yaratadi, qavat va joyini biriktiradi.
- Kategoriyalar va bosh sahifadagi tanlangan do'konlarni belgilaydi.
- Xaridor xabarlariga botda javob beradi, `/news` bilan kanalga yangilik yuboradi.
- Markaz haqidagi nomaqbul fikrni yashiradi.
- Do'konlarning mahsulot, narx, aksiya va buyurtmalariga aralashmaydi.

### Superuser (texnik mas'ul)
- Admin va ijarachi hisoblarini boshqaradi.
- Yo'qolgan 2FA qurilmasini tiklaydi.
- Shikoyat qilingan fikrlarni hal qiladi, yuborilmagan xabarlarni ko'radi.

Batafsil: [admin panel yo'riqnomasi](docs/ADMIN_GUIDE.md).

## Sayt qanday ishlaydi

| Sahifa | Nima bor |
|---|---|
| `/` Bosh sahifa | Markaz ma'lumoti, tanlangan do'konlar, aksiyalar, videolar |
| `/shops` | Do'konlar ro'yxati, qidiruv va filtr |
| `/shops/...` | Do'kon sahifasi: mahsulotlar, aloqa, rasm, video, fikrlar |
| `/map` | Qavat xaritasi: yaqinlashtirish, do'kon joyi, bo'sh joylar |
| `/promotions` | Amaldagi aksiyalar (muddati o'tgani yashiriladi) |
| `/cart`, `/orders` | Savat va buyurtmalar (tasdiqlangan xaridor uchun) |
| `/register`, `/login`, `/verify`, `/reset` | Ro'yxatdan o'tish, kirish, tasdiqlash, parolni tiklash |

**Buyurtma yo'li:** ro'yxatdan o'tish → hisobni tasdiqlash → savatga qo'shish → kodni kiritish → buyurtma → ijarachi qabul qiladi → xaridorga xabar → do'konda olish va to'lov.

Sayt telefonga moslashgan.

## Telegram bot qanday ishlaydi

1. Botda **Start** bosing va tilni tanlang.
2. Menyudan katalog, qidiruv, savat, buyurtmalar yoki admin bilan aloqani tanlang.
3. Savat va buyurtma uchun hisob botga bog'lanishi kerak: saytda "Tasdiqlash" sahifasidagi havolani oching, botga **o'z** kontaktingizni yuboring va bot bergan kodni saytga kiriting.
4. Parolni unutsangiz, saytdagi "Parolni tiklash" orqali botga o'ting va kontakt yuboring.

| Buyruq | Kim uchun | Nima qiladi |
|---|---|---|
| `/start`, `/language` | Hamma | Boshlash, tilni almashtirish |
| `/search matn` | Hamma | Do'kon va mahsulot qidirish |
| `/promos` | Ijarachi | Kanalga chiqishni kutayotgan aksiyalar |
| `/report` | Ijarachi | Bugungi buyurtmalar |
| `/news matn` | Markaz admini | Kanalga yangilik yuborish |

## Xavfsizlik

- Admin va ijarachi panellariga ikki bosqichli kirish (authenticator ilovasi).
- Kirish, ro'yxatdan o'tish va kod so'rovlariga urinishlar cheklovi.
- Har bir ijarachi faqat o'z ma'lumotini ko'radi.
- Kirish sessiyasi JavaScript o'qiy olmaydigan cookie'da saqlanadi.
- Parol va kalitlar kodda emas, `.env` faylida.

## Hozircha yo'q

Onlayn to'lov, yetkazib berish va analitika hisobotlari keyingi bosqichga qoldirilgan.

---

# 2-qism: dasturchilar uchun

## Tuzilish

| Qism | Joyi | Texnologiya |
|---|---|---|
| API va admin panellar | `src/backend/` | Python 3.12, Django 5.2 LTS, Django REST Framework |
| Sayt | `src/frontend/` | React 19, TypeScript, Vite |
| Telegram bot | `src/backend/core/bot*.py` | aiogram |
| Baza va navbat | `docker-compose.yml` | PostgreSQL 18, Redis, Celery |

## Kerakli dasturlar

| Tizim | O'rnatish |
|---|---|
| **Linux** | [Docker Engine](https://docs.docker.com/engine/install/) va Compose plugin, Git, [Node.js 24](https://nodejs.org/) |
| **macOS** | [Docker Desktop](https://docs.docker.com/desktop/), Git, Node.js 24 |
| **Windows** | Docker Desktop (WSL 2 bilan), [Git for Windows](https://git-scm.com/download/win), Node.js 24 |

Docker ishga tushirilgan bo'lishi kerak. Kompyuterga Python yoki PostgreSQL o'rnatish shart emas.

## 1. Loyihani yuklab olish

```bash
git clone -c core.autocrlf=input https://github.com/mohirdev-intensive/mall-management-api.git
cd mall-management-api
```

`core.autocrlf=input` Windows'da muhim: aks holda konteyner skripti satr oxiri (CRLF) sababli ishlamasligi mumkin.

## 2. Sozlama fayllarini yaratish

**Linux va macOS:**

```bash
cp .env.example src/backend/.env
cp src/frontend/.env.example src/frontend/.env
```

**Windows (PowerShell):**

```powershell
Copy-Item .env.example src\backend\.env
Copy-Item src\frontend\.env.example src\frontend\.env
```

`src/backend/.env` faylini muharrirda oching va to'ldiring:

```ini
DJANGO_SECRET_KEY=<tasodifiy uzun matn>
DJANGO_CORS_ALLOWED_ORIGINS=http://localhost:5173
DJANGO_CSRF_TRUSTED_ORIGINS=http://localhost:5173
POSTGRES_DB=mall
POSTGRES_USER=mall
POSTGRES_PASSWORD=<o'zingizning parolingiz>
REDIS_PASSWORD=<boshqa parol>
```

Tasodifiy qiymat yaratish (uchala tizimda bir xil):

```bash
docker run --rm python:3.12-slim python -c "import secrets; print(secrets.token_urlsafe(50))"
```

## 3. Backendni ishga tushirish

Barcha tizimlarda bir xil, loyiha ildizida:

```bash
docker compose up -d --build db redis web worker
```

Migratsiyalar avtomatik bajariladi. Tekshirish: <http://localhost:8000/api/v1/health/>

Demo ma'lumot va superuser:

```bash
docker compose exec web python manage.py seed_demo
docker compose exec web python manage.py createsuperuser
```

Admin panel: <http://localhost:8000/admin/>. Birinchi kirishda authenticator ilovasi uchun QR kod chiqadi.

## 4. Saytni ishga tushirish

Yangi terminalda:

```bash
cd src/frontend
npm ci
npm run dev
```

<http://localhost:5173> ni oching. `127.0.0.1` emas, `localhost` ishlating, aks holda kirish saqlanmaydi.

## 5. Telegram bot (ixtiyoriy)

1. [@BotFather](https://t.me/BotFather) da bot yarating va tokenini oling.
2. `src/backend/.env` ga qo'shing:
   ```ini
   TELEGRAM_BOT_TOKEN=<token>
   TELEGRAM_BOT_USERNAME=<bot nomi, @ siz>
   TELEGRAM_CHANNEL_ID=<@kanal, ixtiyoriy>
   ```
3. `src/frontend/.env` ga: `VITE_TELEGRAM_BOT_USERNAME=<bot nomi>`
4. Ishga tushiring va saytni qayta yoqing:
   ```bash
   docker compose up -d
   ```

Tokenni hech qachon git'ga yoki `VITE_` o'zgaruvchisiga yozmang. Bitta token bilan faqat bitta bot nusxasi ishlaydi.

## Email (ixtiyoriy)

Sozlanmasa, xatlar `docker compose logs web` ichida ko'rinadi. Haqiqiy xat uchun `.env` ga `DJANGO_EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend` va `DJANGO_EMAIL_*` qiymatlarini yozing.

## Foydali buyruqlar

```bash
docker compose ps                # xizmatlar holati
docker compose logs -f web       # backend loglari
docker compose logs -f bot       # bot loglari
docker compose down              # to'xtatish (ma'lumot saqlanadi)
docker compose down -v           # DIQQAT: baza va yuklangan fayllar o'chadi
```

## Ko'p uchraydigan muammolar

| Belgi | Yechim |
|---|---|
| `Missing environment variable DJANGO_SECRET_KEY` | `src/backend/.env` yaratilmagan yoki bo'sh |
| Saytda "server bilan aloqa yo'q" | Backend ishlayotganini va `DJANGO_CORS_ALLOWED_ORIGINS` ni tekshiring |
| `port is already allocated` | 8000, 5433 yoki 5173 portini band qilgan dasturni to'xtating |
| `bot` qayta-qayta o'chib yonadi | `TELEGRAM_BOT_TOKEN` yozilmagan |
| Linux'da `permission denied` (Docker) | Foydalanuvchini `docker` guruhiga qo'shing va qayta kiring |
| Windows'da `docker-entrypoint.sh` xatosi | Loyihani 1-banddagi buyruq bilan qayta yuklang |

## Testlar

Har push'da GitHub Actions backend testlarini, sayt lint va build'ini hamda hujjat formatini tekshiradi ([ci.yml](.github/workflows/ci.yml)). Saytni lokal tekshirish: `cd src/frontend`, keyin `npm run lint` va `npm run build`.

## API va hujjatlar

- Swagger: <http://localhost:8000/api/v1/docs/>
- [API.md](docs/API.md) · [OpenAPI](docs/openapi.yaml) · [Postman](docs/postman_collection.json)
- [PRD](docs/PRD.md) · [Arxitektura](docs/ARCHITECTURE.md) · [Bosqichlar](docs/STAGES.md) · [Qarorlar](docs/decisions.md) · [Deploy va rollback](docs/DEPLOY.md) · [Xarita talablari](docs/chizma_talablari.md) · [Changelog](CHANGELOG.md) · [O'rganganlarim](PORTFOLIO.md)

<sub>Mohirdev end-to-end shabloni asosida qurilgan, qarang: <a href="guide/README.md">guide/README.md</a>.</sub>
