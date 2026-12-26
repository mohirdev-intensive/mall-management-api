# Bilim bo'shliqlari jurnali (Learning log)

> AI siz so'ramagan texnik qaror qilganda yoki siz bilmagan narsa chiqqanda shu yerga yozadi.
> Bu fayl portfoliongizning eng qimmatli qismi: u nimani **o'rganganingizni** ko'rsatadi.
> `savol` buyrug'i bilan `needs review` mavzulari bo'yicha o'zingizni tekshiring.

<!-- Format:
## YYYY-MM-DD — <Mavzu> (masalan: SQLite va PostgreSQL)
- **Faza / stage:**
- **Qaror / vaziyat:** nima bo'ldi
- **Nega:** oddiy tilda tushuntirish
- **Muqobil:** nima tanlanmadi va qachon u yaxshiroq bo'lardi
- **Tekshiruv savoli:** ...
- **Holat:** needs review | understood
-->

## 2026-12-24 — Tasdiqlash kodini xavfsiz saqlash
- **Stage / faza:** Phase 4
- **Qaror / vaziyat:** 6 xonali kodning o'zi emas, hash'i saqlanadi; 5 daqiqa, 5 urinish, bir martalik.
- **Nega:** 6 xonali kod atigi million variant. Urinish cheklanmasa, dastur hammasini sinab chiqadi. Baza o'g'irlansa, ochiq kod ko'rinib qoladi.
- **Muqobil:** Kodni ochiq saqlash (sodda, xavfli). Uzun havola (xavfsiz, lekin qo'lda yozib bo'lmaydi).
- **Tekshiruv savoli:** Nega noto'g'ri kod kiritilganda funksiya xato tashlamaydi, balki oddiy `None` qaytaradi?
- **Holat:** needs review

## 2026-12-23 — Outbox: xabar avval bazaga yoziladi
- **Stage / faza:** Phase 4, bot bosqichi
- **Qaror / vaziyat:** Buyurtma holati o'zgarganda `Notification` qatori shu tranzaksiyada yoziladi, Redis'ga faqat ID boradi (`on_commit`). Nazoratchi vazifa qolib ketganlarni qayta yuboradi.
- **Nega:** Redis yoki worker ishlamasa ham xabar bazada turadi. Sinovda Redis to'xtatildi: buyurtma saqlandi, xabar keyin yetkazildi (urinildi).
- **Muqobil:** To'g'ridan-to'g'ri Redis'ga yozish (sodda, lekin xabar yo'qolishi mumkin).
- **Tekshiruv savoli:** Nega vazifa `on_commit` dan keyin navbatga qo'yiladi?
- **Javob (2026-12-24):** "worker qatorni topmasa vazifa tugaydi, keyin nazoratchi qayta yuboradi". Mexanizm to'g'ri. Qo'shimcha: rollback bo'lsa qator umuman yo'q, nazoratchi ham topmaydi va hech narsa yuborilmaydi (xavfsizlik shunda).
- **Holat:** needs review

## 2026-12-23 — Navbat (queue): Celery va Redis
- **Stage / faza:** Phase 4, bot bosqichi
- **Qaror / vaziyat:** `docker compose` ga `redis` (navbat) va `worker` (Celery) qo'shildi.
- **Nega:** Telegram sekin javob bersa yoki ishlamasa, xaridorning so'rovi kutib qolmasligi kerak. Django vazifani Redis'ga yozadi va darhol javob beradi; worker uni keyin bajaradi.
- **Muqobil:** Django ichida to'g'ridan-to'g'ri yuborish (oddiy, lekin sekin va xabar yo'qolishi mumkin). Jadvalni har necha soniyada tekshirish (qo'shimcha servissiz).
- **Tekshiruv savoli:** `web` to'xtab qolsa ham navbatdagi vazifa bajariladimi? `worker` to'xtab qolsa nima bo'ladi?
- **Holat:** needs review

## 2026-12-22 — Cookies and CSRF between two websites
- **Stage / faza:** Stage 5 (React account and cart), Phase 4
- **Qaror / vaziyat:** The React site (Netlify) logs in against the Django API (another domain). Login uses the session cookie; every POST sends the CSRF token in a header. CORS allows the cookie with `credentials: 'include'`.
- **Nega:** A browser does not send cookies to another domain unless the server allows it (CORS credentials) and the cookie is SameSite=None; Secure. Django also checks the Origin header of every POST against CSRF_TRUSTED_ORIGINS. These protect login from forged requests from other sites.
- **Muqobil:** A token in localStorage with an Authorization header (no cookies, but the token is readable by any script on the page, so one XSS could steal it). Or the API on the same domain as the site (simplest, needs one domain).
- **Tekshiruv savoli:** Why does the React site have to send the CSRF token in a header, and why is the cookie not enough on its own when the site is on another domain?
- **Holat:** needs review

## 2026-12-22 — Custom user model and two admin sites
- **Stage / faza:** Stage 2 (0.2.0), Phase 4
- **Qaror / vaziyat:** core.User (AbstractUser) with role (customer, tenant, admin) and phone. Two admin sites: /admin/ for the mall admin, /tenant/ for tenants.
- **Nega:** Django admin only checks is_staff, so role is the one source of truth and is_staff is calculated from it in User.save(). A model that is not registered on the tenant site cannot be opened there, even by a typed URL.
- **Muqobil:** Standard User + Profile (two tables). One admin with get_queryset rules (easy to forget one check).
- **Tekshiruv savoli:** Why is the tenant console safer when a model is not registered on it, and what would happen if we registered the Shop model on both sites without restricting the tenant queryset?
- **Holat:** needs review

## 2026-12-21 — Django LTS versus the newest release
- **Stage / faza:** Stage 1 (0.1.0), Phase 4
- **Qaror / vaziyat:** Django 5.2 LTS tanlandi, eng so'nggi 6.1 emas.
- **Nega:** LTS versiyalar uzoq vaqt xavfsizlik yangilanishi oladi. Yangi, LTS bo'lmagan versiyalar tez o'zgaradi, bu o'rganishda va deployda qo'shimcha ish beradi.
- **Muqobil:** Django 6.1. U yangi funksiyalarga ega, lekin qisqa muddat qo'llab-quvvatlanadi. Keyingi LTS chiqqanda ko'chish mumkin.
- **Tekshiruv savoli:** Nega biz eng so'nggi versiyani emas, LTS ni tanladik? Uni qachon yangilash kerak bo'ladi?
- **Holat:** needs review

## 2026-12-21 — Secrets in .env, settings fail fast without them
- **Stage / faza:** Stage 1 (0.1.0), Phase 4
- **Qaror / vaziyat:** `SECRET_KEY` `settings.py` dan olib tashlandi. Kalit `backend/.env` dan o'qiladi, bo'lmasa Django ishga tushmaydi.
- **Nega:** `startproject` yaratgan kalit kodga yozilgan edi. Kod GitHub ga tushsa, kalit ham tushadi. `.env` esa `.gitignore` da.
- **Muqobil:** Kalitni environment variable orqali serverda o'rnatish (deployda shunday qilamiz). Hozir lokal `.env` qulay.
- **Tekshiruv savoli:** Nega kalit kodda bo'lmasligi kerak? Git tarixiga tushgan sirni qanday tuzatasiz?
- **Holat:** needs review

## 2026-12-21 — Vite proxy instead of CORS in development
- **Stage / faza:** Stage 1 (0.1.0), Phase 4
- **Qaror / vaziyat:** React (5173-port) `/api` so'rovlarini Vite orqali Django (8000-port) ga yo'naltiradi.
- **Nega:** Brauzer bitta origin ko'radi. Django'da CORS sozlamasi kerak emas.
- **Muqobil:** `django-cors-headers`. Bir nechta domen bo'lsa kerak bo'ladi.
- **Tekshiruv savoli:** CORS nima uchun kerak, va qachon proxy yetarli emas?
- **Holat:** needs review

## 2026-12-21 — CORS: separate frontend and API hosts (Netlify and DigitalOcean)
- **Stage / faza:** Stage 1 (0.1.0), Phase 4
- **Qaror / vaziyat:** Frontend Netlify da, API DigitalOcean da. Yuqoridagi proxy qarori bekor qilindi: dev ham production bilan bir xil ishlaydi. Django `django-cors-headers` bilan faqat ro'yxatdagi originlarga ruxsat beradi.
- **Nega:** Brauzer "origin" ni (sxema + domen + port) tekshiradi. Boshqa origin dan kelgan so'rovga server `Access-Control-Allow-Origin` yuborsa, brauzer javobni o'qishga ruxsat beradi. Proxy production dagi muammoni yashirardi.
- **Muqobil:** Bitta domen (nginx hamma narsani bir joydan beradi). Bu bizning hosting tanlovimizga mos emas.
- **Tekshiruv savoli:** "Origin" nima? Server nega CORS header yuboradi, brauzer nimani to'xtatadi? Nega ro'yxat bo'sh bo'lsa hamma so'rov bloklanadi?
- **Holat:** needs review

## 2026-12-21 — Docker: the backend image contains no secrets
- **Stage / faza:** Stage 1 (0.1.0), Phase 4
- **Qaror / vaziyat:** Backend Docker image da ishlaydi (gunicorn, `app` foydalanuvchisi). `.dockerignore` `**/.env` ni chiqarib tashlaydi. Sirlar `docker-compose.yml` orqali `env_file` bilan konteynerga run vaqtida beriladi.
- **Nega:** Image ni hamma yuklab olishi mumkin (registry). Sir image ga yozilgan bo'lsa, u tarixda qoladi, xuddi git kabi.
- **Muqobil:** `ENV` buyrug'i bilan Dockerfile ichiga sir yozish (xato). Docker secrets (katta loyihalar uchun).
- **Tekshiruv savoli:** Image ichida `.env` bor-yo'qligini qanday tekshirdik? `image` va `container` farqi nima?
- **Holat:** needs review

## 2026-12-21 — Vite: variables with the VITE_ prefix are public
- **Stage / faza:** Stage 1 (0.1.0), Phase 4
- **Qaror / vaziyat:** `VITE_API_BASE_URL` brauzer bundle ichiga tushadi. Frontend `.env` da sir bo'lmaydi; sirlar faqat backend `.env` da.
- **Nega:** Brauzerdagi kodni hamma o'qiy oladi. `VITE_` prefiksi Vite tomonidan kodga "ko'chiriladi".
- **Muqobil:** Secret ni frontend orqali emas, backend API orqali ishlatish (shunday qilamiz).
- **Tekshiruv savoli:** Nega frontend `.env` ga API kalit yozish xavfli? Shunday kalit qayerda saqlanishi kerak?
- **Holat:** needs review

## 2026-12-22 — Per-language columns versus a translation table
- **Stage / faza:** Stage 2 (0.2.0) tayyorlik, Phase 4
- **Qaror / vaziyat:** Har bir matn maydoni 4 ta ustunda saqlanadi: `name_uz_lat`, `name_uz_cyr`, `name_ru`, `name_en`. Hammasi majburiy. Tarjima jadvali keyingi versiyaga qoldirildi.
- **Nega:** Bitta til ikkinchisiga tarjima qilinsa, ma'no o'zgarishi mumkin. Ustunlar sodda, Django admin bilan ishlaydi va qidiruvni bitta `icontains` bilan bajarish mumkin.
- **Muqobil:** Alohida tarjima jadvali (`django-parler` kabi). Ko'p tilga kengaytirish oson, lekin model va admin murakkablashadi. Keyingi versiya uchun saqlab qo'yildi.
- **Tekshiruv savoli:** Nega ustunlar nomida til kodi aniq bo'lishi kerak (`uz_lat` va `uz_cyr`)? Tarjima jadvali qachon foydali bo'ladi?
- **Holat:** needs review

## 2026-12-25 — Callback data is user input
- **Stage / faza:** Stage 6 (bot), Phase 4
- **Qaror / vaziyat:** Botdagi tugma faqat qisqa matn yuboradi (`add:<id>`, 64 baytgacha). Har bir savat va buyurtma amali shu tugmani bosgan odamning Telegram ID si bo'yicha tekshiriladi.
- **Nega:** Tugma matnini soxtalashtirish yoki eski xabardagi tugmani bosish mumkin. ID ni bilish ruxsat degani emas.
- **Muqobil:** Tugma matniga foydalanuvchi ID sini yozish (soxtalashtiriladi, noto'g'ri).
- **Tekshiruv savoli:** Nega buyurtmani ochishda `pk` bilan birga `user=user` filtri ham kerak?
- **Holat:** needs review

## 2026-12-25 — Polling versus webhook
- **Stage / faza:** Stage 6 (bot), Phase 4
- **Qaror / vaziyat:** Lokalda bot Telegram'dan o'zi so'raydi (polling), serverda Telegram bizga yuboradi (webhook). Webhook so'rovi maxfiy kalit bilan tekshiriladi.
- **Nega:** Webhook manzili internetga ochiq: kalitsiz har kim soxta "foydalanuvchi xabari" yubora oladi. Lokal kompyuterda ochiq https manzil yo'q, shuning uchun polling.
- **Muqobil:** Serverda ham polling (soddaroq, lekin qarorda webhook tanlangan).
- **Tekshiruv savoli:** Webhook'da maxfiy kalit bo'lmasa, hujumchi nima qila oladi?
- **Holat:** needs review

## 2026-12-25 — Scheduled jobs and alerts must be safe to run twice
- **Stage / faza:** Stage 6 (bot), Phase 4
- **Qaror / vaziyat:** Kunlik hisobot bir admin va bir kun uchun bir marta yoziladi. Yuborilmagan xabar `alerted_at` bilan belgilanadi; ogohlantirishning o'zi boshidan belgilangan.
- **Nega:** Vazifa qayta ishga tushishi mumkin. Belgisiz admin bir xil xabarni qayta-qayta oladi, yuborilmagan ogohlantirish esa yangi ogohlantirish tug'diradi (cheksiz aylanish).
- **Muqobil:** Redis'da bayroq saqlash (qayta ishga tushsa yo'qolishi mumkin, baza ishonchliroq).
- **Tekshiruv savoli:** Ogohlantirish xabarining o'zi yuborilmasa, nega yangi ogohlantirish chiqmaydi?
- **Holat:** needs review

## 2026-12-25 — Docker volume and uploaded files
- **Stage / faza:** Stage 4, Phase 4
- **Qaror / vaziyat:** Yuklangan fayllar `media` volume'da saqlanadi. Oldin ular konteyner ichida edi.
- **Nega:** Konteyner qayta qurilganda ichidagi fayllar o'chadi; volume konteynerdan tashqarida yashaydi. Baza uchun `pgdata` ham shu sababdan bor.
- **Muqobil:** Object storage (S3, DigitalOcean Spaces): bir nechta server va katta videolar uchun.
- **Tekshiruv savoli:** Nega baza saqlanib qolar, rasmlar esa yo'qolar edi?
- **Holat:** needs review

## 2026-12-25 — Least privilege: list what a role may do
- **Stage / faza:** Stage 4, Phase 4
- **Qaror / vaziyat:** `admin` roli oldin hamma narsaga `True` qaytarardi. Endi har rolning ruxsatlar ro'yxati bor, hamma narsa faqat superuserda.
- **Nega:** «Hammasi mumkin, keraklisini yopamiz» usulida yangi model qo'shilsa, u ham avtomatik ochiq qoladi. Ro'yxat usulida yangi narsa yopiq tug'iladi.
- **Muqobil:** Django Group va permissionlarni bazada berish (moslashuvchan, lekin har muhitda sozlash kerak).
- **Tekshiruv savoli:** Ertaga yangi `Coupon` modeli qo'shilsa, markaz admini uni ko'ra oladimi? Nega?
- **Holat:** needs review

## 2026-12-25 — Generating SVG maps from a script
- **Stage / faza:** Stage 4, Phase 4
- **Qaror / vaziyat:** 5 qavat chizmasi qo'lda emas, `scripts/make_floor_maps.py` bilan chiziladi. Har bosiladigan do'konda `id` bor, u admin'dagi "Zone ID" ga yoziladi. "3D" aslida izometrik proyeksiya (2D vektorlar).
- **Nega:** Zina, lift va hojatxona hamma qavatda bir joyda turishi kerak; kod buni kafolatlaydi va o'zgartirish bir joyda qilinadi.
- **Muqobil:** Figma yoki Inkscape'da qo'lda chizish (chiroyliroq detallar, lekin o'zgartirish qiyin).
- **Tekshiruv savoli:** SVG'dagi `id` va bazadagi `zone_id` mos kelmasa, saytda nima bo'ladi?
- **Holat:** needs review

## 2026-12-25 — Driving the Django admin from a script
- **Stage / faza:** Stage 4, Phase 4
- **Qaror / vaziyat:** `scripts/upload_floor_maps.py` brauzerdek ishlaydi: login, formani o'qish, CSRF token bilan multipart POST.
- **Nega:** Admin ruxsatlari va SVG tekshiruvi ham sinaladi. Parol kodga yozilmaydi (so'raladi yoki muhit o'zgaruvchisidan olinadi).
- **Muqobil:** Django management command (qisqaroq va ishonchliroq, lekin admin panelni sinamaydi).
- **Tekshiruv savoli:** CSRF token nima uchun kerak va script uni qayerdan oldi?
- **Holat:** needs review

## 2026-12-25 — Two-factor login with TOTP (django-otp)
- **Stage / faza:** Phase 4
- **Qaror / vaziyat:** `/admin/` va `/tenant/` ga parol + authenticator ilovasi kodi.
- **Nega:** Server va telefon bitta sirli kalitni biladi; kod shu kalit va joriy vaqtdan (30 soniya) hisoblanadi, shuning uchun internet yoki SMS kerak emas.
- **Muqobil:** Telegram orqali kod (bot ishlamasa admin kira olmay qoladi).
- **Tekshiruv savoli:** Nega telefon vaqti noto'g'ri bo'lsa kod o'tmaydi?
- **Holat:** needs review

## 2026-12-26 — Prefetch with a subquery (N+1)
- **Stage / faza:** Phase 4
- **Qaror / vaziyat:** `floors/` javobidagi bo'sh joylar `Prefetch('spaces', queryset=...filter(~Exists(do'kon)))` bilan olinadi.
- **Nega:** Qavatlar soni qancha bo'lsa ham so'rovlar soni 3 ta qoladi; band joylar bazaning o'zida chiqarib tashlanadi.
- **Muqobil:** Har bir qavat uchun alohida so'rov (N+1) yoki hammasini olib Python'da saralash.
- **Tekshiruv savoli:** N+1 muammosi nima va uni qaysi test ushlaydi?
- **Holat:** needs review

## 2026-12-26 — "Ma'lumot yo'q" degani "bo'sh" degani emas
- **Stage / faza:** Phase 4
- **Qaror / vaziyat:** Do'koni ham, holati ham yo'q joy saytda "ma'lumot yo'q" deb ko'rsatiladi; "ijaraga beriladi" faqat admin belgilaganda.
- **Nega:** Do'kon draft bo'lishi yoki zone_id xato yozilishi mumkin; sayt taxmin qilsa band joyni ijaraga e'lon qiladi.
- **Muqobil:** Frontend do'konsiz har qanday joyni bo'sh deb hisoblashi.
- **Tekshiruv savoli:** Nega joy holatini frontend o'zi hisoblamaydi?
- **Holat:** needs review

## 2026-12-26 — SMTP and secrets in settings
- **Stage / faza:** Phase 4
- **Qaror / vaziyat:** email server manzili, login va parol `.env` dan o'qiladi; `EMAIL_TIMEOUT = 10`.
- **Nega:** parol git'ga tushmaydi; timeout bo'lmasa javob bermayotgan server so'rovni osiltirib qo'yadi.
- **Muqobil:** email xizmatining API kutubxonasi (yana bitta bog'liqlik).
- **Tekshiruv savoli:** `.env` va `.env.example` farqi nima?
- **Holat:** needs review

## 2026-12-26 — Password reset and account pre-hijacking
- **Stage / faza:** Phase 4
- **Qaror / vaziyat:** bot orqali tiklashda telefon tasdiqlanadi, eski sessiyalar tugatiladi, tasdiqlanmagan hisobning email'i o'chiriladi.
- **Nega:** kimdir boshqa odamning raqami bilan oldindan hisob ochib, o'z email'ini qoldirishi mumkin; u keyin qayta kira olmasligi kerak.
- **Muqobil:** faqat parolni almashtirish (hujumchining email'i va sessiyasi qolib ketadi).
- **Tekshiruv savoli:** parol almashgandan keyin eski refresh token nega bekor qilinishi kerak?
- **Holat:** needs review

## 2026-12-26 — Mustaqil review va "qulaylik yoki xavfsizlik" tanlovi
- **Stage / faza:** Phase 4
- **Qaror / vaziyat:** alohida reviewer 10 ta muammo topdi, 8 tasi tuzatildi. Bot orqali tiklashda tasdiqlangan email saqlanadi, lekin qayta tasdiqlanishi kerak.
- **Nega:** email tasdiqlangan bo'lib qolsa, sizning raqamingizga hisob ochgan odam uni qaytarib olardi; o'chirilsa, haqiqiy mijoz manzilini yo'qotardi.
- **Muqobil:** o'chirish (sodda, mijozga noqulay) yoki saqlash (qulay, xavfli).
- **Tekshiruv savoli:** nega eski email tasdiqlash havolasi parol almashgandan keyin ishlamasligi kerak?
- **Holat:** needs review

## 2026-12-26 — CI va CD farqi
- **Stage / faza:** Phase 4 -> 5
- **Qaror / vaziyat:** GitHub Actions'da CI yozildi (backend testlari, sayt lint va build, hujjat formati); CD keyinga qoldirildi.
- **Nega:** CI har push'da kodni toza mashinada tekshiradi, "menda ishlayapti" muammosini ushlaydi. CD serverga o'zi joylaydi, unga server kaliti va sinalgan qo'lda deploy kerak.
- **Muqobil:** testlarni faqat o'z kompyuterida ishlatish (unutilishi oson). CI va CD'ni birga qilish (qo'lda deploy ishlagandan keyin yaxshi).
- **Tekshiruv savoli:** nega CI'da baza paroli ochiq yozilsa bo'ladi, lekin server `.env` dagi parol yozilmaydi?
- **Holat:** needs review

## 2026-12-27 — prod branch va branch protection
- **Stage / faza:** Phase 5
- **Qaror / vaziyat:** server faqat `prod` dan yangilanadi; `prod` ga faqat `main` dan PR.
- **Nega:** workflow faqat xabar beradi, taqiqni GitHub ruleset qo'yadi (majburiy tekshiruv va PR).
- **Muqobil:** `main` dan to'g'ridan-to'g'ri deploy (sodda, har bir merge jonli bo'ladi).
- **Tekshiruv savoli:** nega CI yiqilsa ham ruleset bo'lmasa kod prod'ga kirib ketadi?
- **Holat:** needs review

## 2026-12-27 — Umumiy reverse proxy va alohida prod compose
- **Stage / faza:** Phase 5
- **Qaror / vaziyat:** serverda port ochilmaydi; Caddy `proxy` tarmog'i orqali faqat `web` ni ko'radi.
- **Nega:** baza porti internetga chiqmaydi; 80/443 ni bitta Caddy boshqaradi.
- **Muqobil:** portni `127.0.0.1` ga bog'lash (bitta loyihali serverda yetarli).
- **Tekshiruv savoli:** nega `db` xizmati `proxy` tarmog'iga ulanmaydi?
- **Holat:** needs review
