# Research

> Faza 2. Har bir fakt manba havolasi va tekshirilgan sana bilan. Faktlar va fikrlar alohida.

- **Sana:** 2026-12-19 (barcha manbalar shu kuni qidiruv orqali ko'rilgan; sahifalarning o'zi ochib tekshirilmagan, ayrimlari "tekshirilmagan" deb belgilangan)
- **Loyiha:** savdo markazi onlayn portali (`projects/mall-portal`). 27-dekabrgacha asosiy qism, sodda bot va admin panel bilan (OPEN_QUESTIONS #15, #17).

## 1. O'xshash loyihalar

| Loyiha | Havola | Nimasi yaxshi | Nimasi yomon / ehtiyotkorlik |
|---|---|---|---|
| Mappedin mall galereyasi (The Florida Mall, Sawgrass Mills, Phipps Plaza) | https://www.mappedin.com/map-gallery/the-florida-mall/ | Har bir do'konni xaritada bosish mumkin, qavatlar o'rtasida o'tish bor | Yirik vendor. Ko'rsatmalar marketing, sahifani o'zimiz tekshirmadik. Qimmat, bizga kerak emas |
| Malls.com katalogi | https://www.malls.com/maps/ | Bepul katalog: har do'kon qavati va qo'shnilari bilan bog'langan | Asosan AQSh markazlari. Dizayn eskiroq (tekshirilmagan) |
| expofp | https://expofp.com/shopping-center-floor-plans | Qavat rejasini o'zi chizish va HTML ga joylash | Vizual muharrir. Bizning ma'lumotlar bazasi bilan bog'lanmaydi |
| Codrops "Interactive 3D Mall Map" (2016) | https://tympanus.net/codrops/2016/04/13/interactive-3d-mall-map/ | Yon panelda qidiruv, 3D ko'rinish | 2016 yil, 3D bizga kerak emas. Faqat g'oya uchun |
| Universitet vizualizatsiya hisoboti | https://people.cs.uct.ac.za/~mkuttel/vis 2/VIS_Report.html | So'rovda do'konni yorqin ajratib ko'rsatish yaxshi deyilgan. Rang kaliti tushunarsiz bo'lsa, zarar | Akademik hisobot, cheklangan |

**Xulosa (fakt):** Mall xaritalari ko'pincha ikkita narsaga tayanadi: qavat rasmi, va do'konlarni rasmdagi zonalar bilan bog'lash. Do'konni tanlaganda uni rangda ajratish eng keng uchraydigan usul.

## 2. Qiyin qismlar va ularni hal qilish usullari

### 2.1. Interaktiv qavat xaritasi (SVG)

| Variant | Nima beradi | Manba | Holat |
|---|---|---|---|
| `react-floor-map` (@chakkun1121) | Zoom, pan, click. Har bir do'kon "group" sifatida, xarita o'zgarmaydi | https://www.pkgstats.com/pkg:@chakkun1121/react-floor-map | Tekshirilmagan: versiya, faolligi, litsenziya noma'lum |
| `react-svg-pan-zoom` | SVG uchun pan va zoom, pinch-to-zoom. Do'konni bosish va rangni o'zimiz yozamiz | https://www.npmjs.com/package/react-svg-pan-zoom | Yetuk komponent (tekshirilmagan: oxirgi versiya sanasi) |
| `svg-pan-zoom` (ariutta/mkubdev fork) | Freymvorkdan mustaqil. Multi-touch | https://github.com/mkubdev/svg-pan-zoom | Tekshirilmagan |
| Qo'lda yozish | To'liq nazorat, transform matritsasi | https://blog.rapid7.com/2016/05/25/building-svg-maps-with-react/ | 2016 yil maqolasi, lekin usul o'zgarmagan |

**Fakt:** Qidiruv natijasida hech bir kutubxona "do'konni bosish va ajratish" ni tayyor holda bermadi. Bu qismni o'zimiz yozamiz.

### 2.2. Telegram bot va Mini App

- Telegram Mini App ni bot menyusidagi tugma orqali ochish mumkin (`setChatMenuButton`). Manba: https://core.telegram.org/bots/webapps va https://core.telegram.org/bots/features (tekshirilmagan: to'liq parametrlar, Bot API rasmiy hujjatidan tekshirish kerak).
- Bot kutubxonasi (Node.js): **grammY** va **Telegraf**. Fakt: grammY o'zini Telegraf dan osonroq deb ko'rsatadi (manba: https://grammy.dev/resources/comparison — bu grammY ning o'z sahifasi, shuning uchun taraflama). Telegraf katta o'rnatilish bazasiga ega (npm ko'rsatkichlari, tekshirilmagan). Manba: https://npm-compare.com/discord.js,grammy,telegraf
- Python variant **aiogram** ham bor, lekin bizning stack JavaScript bo'lsa, kerak emas.

### 2.3. O'zbek tilida qidiruv (lotin va kirill)

- **Node.js uchun:** `lotin-kirill` (npm). Lotin 1995, lotin 2026 va kirill o'rtasida o'giradi. Apostrof belgilari turlicha yozilishi mumkinligini hisobga oladi. Manba: https://cdn.jsdelivr.net/npm/lotin-kirill@1.2.0/README.md (versiya 1.2.0, litsenziya tekshirilmagan).
- **Python uchun:** `alifbo` kutubxonasining `fold_search_key` funksiyasi: `fold_search_key("Шавкат") == fold_search_key("Shavkat")` — True. Manba: https://pypi.org/project/alifbo/ (muallif izohi: yangi qonun hali kuchga kirmagan).
- **Fakt:** o'zbek tili uchun ikkita yozuv (lotin va kirill) va yangi lotin imlosi bor. Qidiruv ikkalasini ham topishi kerak.

### 2.4. Admin panel (kontent boshqaruvi)

| Variant | Litsenziya (qisqa) | Manba | Izoh |
|---|---|---|---|
| Payload CMS | MIT (enterprise alohida). Admin Next.js ichida, `/admin` | https://focusreactive.com/blog/payload-vs-strapi-vs-directus/ | Next.js bilan bir loyihada. Ijarachi kabineti uchun rollar bor |
| Strapi | Core MIT, RBAC va SSO pullik | https://strapi.io/headless-cms/comparison/strapi-vs-directus | Admin React. Muharrirlarga oson |
| Directus | Litsenziya bahsli: BSL 1.1 (5 mln dollargacha bepul) deb yozilgan. Tekshirish kerak | https://directus.com/resources/best-headless-cms-in-2026 | Ishonchsiz: litsenziya matni aniq emas, rasmiy sahifadan tekshirish kerak |

**Fakt:** Payload va Strapi permissive (MIT) litsenziyaga ega. Directus litsenziyasi manbalarda bir-biriga zid.

### 2.5. Hosting va ma'lumotlar bazasi

- **Vercel Hobby (bepul):** faqat shaxsiy, noncommercial foydalanish uchun. Manba: https://vercel.com/docs/plans/hobby (ko'rilgan). **Muhim:** bu savdo markazi loyihasi tijorat hisoblanadi, shuning uchun Hobby ga joylash mumkin emas. Pro yoki boshqa hosting kerak (narx tekshirilmagan).
- **Vercel Hobby cheklovlari:** 200 ta loyiha, kuniga 100 ta deploy, runtime loglar 1 soat saqlanadi (docs.vercel.com, tekshirilmagan).
- **Supabase (Postgres) bepul tarifi:** tekshirilmagan. Qidiruv natija bermadi.

## 3. Stack va vositalar (variantlar)

| Variant | Afzalligi | Kamchiligi | Narx / bepul limit | Manba |
|---|---|---|---|---|
| **Next.js (React)** + Payload CMS + PostgreSQL | Bitta loyiha: sayt, API, admin. SEO yaxshi. Dasturchi uchun ko'p materiallar | Murakkab model (RSC, cache). O'rganish vaqti | Next.js bepul. Hosting: Pro kerak (Hobby taqiqlangan) | https://thebcms.com/blog/best-frontend-frameworks-for-seo/ |
| Astro + Strapi | Statik sayt juda tez, Lighthouse yuqori | Qavat xaritasi va kabinet uchun ikkita alohida loyiha kerak | Astro bepul | https://tech-insider.org/astro-vs-nextjs-vs-nuxt-2026/ |
| Nuxt (Vue) + Directus | Vue jamoasi uchun yaxshi | Litsenziya (Directus) noaniq, dasturchi bilimi Vue ga bog'liq | Noaniq | https://naturaily.com/blog/nuxt-vs-next |

**Fakt (manbalarga ko'ra):** Astro statik kontent saytida tezroq, lekin manbalar o'zaro ziddiyatli va ko'pchilik fikr-blog. Bizning sayt dinamik (kabinet, admin, qidiruv), shuning uchun Next.js ga yaqinroq.

## 4. AI modellar / API lar

Mahsulotda AI ishlatilmaydi (TZ da ko'rsatilmagan). Shu sababli bu bo'lim bo'sh.

## 5. Tavsiya (fikr, fakt emas)

1. **Sayt va API:** Next.js (React). Sababi: bitta repo, dasturchi uchun eng ko'p misollar, admin va kabinet bilan bitta loyihada bo'ladi. 27-dekabr muddati uchun eng kam ulanish.
2. **Admin panel:** Payload CMS. Sababi: MIT litsenziya, Next.js ichida, rollar bor. Alternativa: Prisma va o'z admin sahifalari (ko'proq ish, lekin nazorat ko'proq). Qaror `docs/decisions.md` da.
3. **Ma'lumotlar bazasi:** PostgreSQL. Hosting variantini (Supabase yoki boshqa) tekshirish kerak, chunki bepul limit noma'lum.
4. **Qavat xaritasi:** `react-svg-pan-zoom` + do'konlarni bosish va rangni o'zimiz yozamiz. `react-floor-map` ni 1 soat ichida tekshiramiz, agar ma'lumot modeli mos kelsa, ishlatamiz.
5. **Telegram bot:** grammY (Node.js), bot webhook orqali Next.js ichidagi API ga ulanadi. Mini App xarita uchun.
6. **Qidiruv (lo'tin/kirill):** `lotin-kirill` (JavaScript stack uchun).
7. **Hosting:** Vercel Hobby **ishlatilmaydi** (tijorat). Pro yoki boshqa tarif, narxi tekshiriladi.

**Ochiq tekshiruvlar** (keyingi qadam, vaqt bo'lsa):
- Supabase bepul limitlari (tekshirilmagan).
- `react-floor-map` faolligi va litsenziyasi (tekshirilmagan).
- Directus litsenziyasi (agar Payload o'rniga ko'rilsa).
- Vercel Pro narxi va o'rnatish sharti.

## 6. Ochiq tekshiruvlar natijasi (2026-12-20)

> Stack qarori o'zgardi (Django + aiogram, `decisions.md`). Shu sababli quyidagilarning ayrimlari endi kerak emas, lekin fakt sifatida qoldirildi.

- **Vercel Hobby:** rasmiy hujjat: Hobby faqat noncommercial, shaxsiy foydalanish uchun. Tijorat uchun Pro yoki Enterprise. Shubhali bo'lsa Vercel support'ga murojaat. Jamoa forumidagi javoblar rasmiy emas. Ichki, daromad keltirmaydigan biznes vositalari bo'yicha rasmiy javob topilmadi. Manba: https://vercel.com/docs/plans/hobby ; https://vercel.com/docs/limits/fair-use-guidelines. **Holat:** Django loyihasi uchun Vercel dolzarb emas, hosting phase 5 da tanlanadi.
- **Supabase (bepul tarif):** har bir faol loyihaning bazasi 500 MB gacha (pricing sahifasi). Bepul loyiha kam faollikdan keyin pauzaga tushadi, Supabase ogohlantirish emaili yuboradi. Bepul tarifda 2 ta faol loyiha. Pullik tarifdagi loyiha pauzaga tushmaydi. Manba: https://supabase.com/pricing ; https://supabase.com/docs/guides/platform/free-project-pausing. **Xavf:** 27-dekabr demo paytida bepul loyiha pauzada bo'lishi mumkin. Bu hosting qarorida hisobga olinadi.
- **Directus litsenziyasi:** BSL 1.1 da $5 mln dan kam daromadli tashkilotlar uchun bepul deb yozilgan. Keyinroq Directus MSCL va "Innovation Grant" modeliga o'tganini e'lon qildi: daromad <$5 mln va xodimlar <50 bo'lsa, to'liq platforma bepul. Qachon kuchga kirgani aniq emas. Manbalar: https://directus.io/blog/why-we-are-relicensing-directus ; https://directus.io/blog/directus-v12-license-change. **Holat:** Directus tanlanmadi (Django admin), shuning uchun dolzarb emas.
- **react-floor-map:** npm README pkgstats mirror'da topildi (v1.0.3). Peer dependency: react, react-dom, lucide-react, motion, react-markdown. Maqsad: maktablar, tadbirlar, savdo markazlari. Rasmiy GitHub repo, litsenziya va relizlar tarixi tasdiqlanmadi. Manba: https://www.pkgstats.com/pkg:@chakkun1121/react-floor-map. **Holat:** xarita qarori keyinga qoldirilgan (OPEN_QUESTIONS #19), shuning uchun hozir tekshirish shart emas.

## Manbalar

- Telegram Mini Apps: https://core.telegram.org/bots/webapps — tekshirildi 2026-12-19 (qidiruv natijasi orqali)
- Telegram Bot features: https://core.telegram.org/bots/features — tekshirildi 2026-12-19 (qidiruv natijasi orqali)
- Next.js vs Nuxt vs Astro (2026): https://tech-insider.org/astro-vs-nextjs-vs-nuxt-2026/ — tekshirildi 2026-12-19 (qidiruv natijasi orqali)
- Payload vs Strapi vs Directus: https://focusreactive.com/blog/payload-vs-strapi-vs-directus/ — tekshirildi 2026-12-19 (qidiruv natijasi orqali)
- Mappedin mall galereyasi: https://www.mappedin.com/map-gallery/the-florida-mall/ — tekshirildi 2026-12-19 (qidiruv natijasi, sahifa ochilmagan)
- Vercel Hobby plan: https://vercel.com/docs/plans/hobby — tekshirildi 2026-12-19 (qidiruv natijasi orqali)
- grammY taqqoslash: https://grammy.dev/resources/comparison — tekshirildi 2026-12-19 (grammY ning o'z sahifasi)
- lotin-kirill (npm): https://cdn.jsdelivr.net/npm/lotin-kirill@1.2.0/README.md — tekshirildi 2026-12-19
- alifbo (PyPI): https://pypi.org/project/alifbo/ — tekshirildi 2026-12-19
- react-svg-pan-zoom (npm): https://www.npmjs.com/package/react-svg-pan-zoom — tekshirildi 2026-12-19

## AI video tools for the demo video (checked 2026-12-26)
Facts below come from third-party reviews, not vendor pages; prices and free credits conflict between them.
- Kling: start and end frame control; paid plans reported from about $7–9/month; free clips carry a watermark. https://www.flowjam.com/blog/kling-ai-review-2026 , https://www.gamsgo.com/blog/kling-price
- Veo 3.1 (Google Flow): 4/6/8 s clips, first and last frame, up to 3 reference images; Google AI Pro reported at $19.99/month; one source says some Veo 3.1 tiers left Flow on 2026-12-05 (not confirmed). https://toyboxai.io/blog/veo-3-pricing/ , https://voyager.so/resources/models/veo-3-1
- Runway: reported $12–15/month, strong camera control. https://mstudio.ai/insights/best-ai-video-generator-2026
- Opinion (recommendation): Kling with start/end frames; no AI tool is expected to keep a floor plan exact, so add labels in a video editor and mark the video as AI demo.
