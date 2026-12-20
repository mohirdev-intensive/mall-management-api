# Xarita texnologiyalari bo‘yicha qarorlar asoslari

> Ushbu hujjat `xarita_bilan_ishlash.md` hujjatidagi texnik qarorlar nima sababdan tanlanganini, qaysi real savdo markazi tajribalari o‘rganilganini va taklif qilinayotgan mustaqil tizimning afzalliklarini tushuntiradi.

---

## 1. Qisqa xulosa

Loyiha uchun **Django REST Framework + PostgreSQL + React/TypeScript + SVG** asosidagi mustaqil indoor-map tizimi tanlandi.

Bu qarorning asosiy sababi: loyiha faqat xaritani ko‘rsatmasligi, balki do‘konlar katalogi, qavatlar, xarita geometriyasi, navigatsiya grafigi va administrator boshqaruvini yagona ma’lumotlar modelida birlashtirishi kerak.

Birinchi bosqichda 2D SVG tanlanadi. Bu 3D’ni butunlay rad etish emas; aksincha, 3D uchun kerak bo‘ladigan toza geometriya va obyekt identifikatorlarini oldindan tayyorlashdir.

---

## 2. Ko‘rib chiqilgan savdo markazlari va yechimlar

### 2.1. The Dubai Mall

**Rasmiy saytlar:**
- [Store Directory](https://www.thedubaimall.com/en/store-directory)
- [Visitor services](https://www.thedubaimall.com/en/services)

**Texnik case study:**
- [Mappedin — The Dubai Mall case study](https://www.mappedin.com/resources/case-study/navigating-5m-sqft-of-premium-retail-space-at-the-dubai-mall/)
- [Mappedin — Dubai Mall launch announcement](https://www.mappedin.com/resources/news/mappedin-launches-its-indoor-mapping-solution-at-the-dubai-mall/)

Mappedin’ning Dubai Mall bo‘yicha case study hujjatida quyidagilar aytiladi:
- Dubai Mall veb-saytidagi wayfinding uchun Mappedin Web SDK integratsiya qilingan.
- Xarita 3D ko‘rinish, zoom va tilt imkoniyatlariga ega bo‘lgan.
- Case study’da xarita rendering va navigatsiya Mappedin cloud’da bajarilgani qayd etilgan.
- Mobil ilovada Senion bilan hamkorlikda indoor positioning qo‘llangan; case study BLE beacon’lar telefon joylashuvini yangilab turganini bayon qiladi.
- Mappedin CMS foydalanuvchi qidiruv va marshrut harakatlari bo‘yicha analytics taqdim etgan.

**Biz oladigan xulosalar:**
1. Do‘kon katalogi va xarita bir-biriga bog‘langan bo‘lishi kerak.
2. Qavatlar va joylashuv ma’lumotlari alohida strukturali ma’lumot sifatida boshqarilishi kerak.
3. 3D xarita foydali, lekin navigatsiya uchun to‘g‘ri geometriya va yo‘l grafigi undan ham muhim.
4. Avtomatik “men shu yerdaman” funksiyasi alohida indoor positioning infratuzilmasini talab qiladi.
5. Analytics keyinchalik savdo markazi boshqaruviga foyda keltirishi mumkin.

**Manba cheklovi:** bu case study Mappedin’ning o‘z mijoz loyihasi haqidagi materialidir. U 2019-yilda e’lon qilingan va keyin yangilangan; undagi tarixiy texnik tafsilotlarni bugungi saytning har bir frontend komponenti aynan shunday ishlaydi, deb talqin qilmaslik kerak.

### 2.2. Mall of the Emirates

**Rasmiy xarita:** [Mall of the Emirates — Map](https://www.malloftheemirates.com/en/map)

Ko‘rib chiqilgan foydalanuvchi interfeysida:
- do‘kon tanlanganda nomi va qavati ko‘rsatiladi;
- telefon va saytga o‘tish imkoniyati bor;
- kategoriya bo‘yicha katalog;
- qavat almashtirish;
- qidiruv;
- boshlang‘ich nuqtani tanlash;
- QR kod orqali telefonda davom ettirish;
- “Navigate To / From” kabi yo‘nalish funksiyasi mavjud.

**Biz oladigan xulosalar:**
- Do‘kon kartasi xarita bilan birga ishlashi kerak.
- Kategoriya navigatsiyasi foydalanuvchining qidiruvini yengillashtiradi.
- Qavat tanlagich doim ko‘rinadigan va tushunarli bo‘lishi kerak.
- QR kod desktop’dan mobil qurilmaga o‘tishni yengillashtiradi.
- Do‘kon ma’lumotlari (telefon, sayt, ish vaqti, tavsif) katalogdan boshqarilishi kerak.

**Texnologiya haqida ehtiyotkorlik:** Mall of the Emirates’ning aynan ushbu web xaritasi qaysi frontend kutubxonasi yoki backend’da yozilganini ko‘rilgan ochiq sahifadan ishonchli tasdiqlab bo‘lmadi. Shu sababli unga React, Three.js yoki muayyan xarita SDK’si ishlatilgan deb da’vo qilinmaydi. U bu hujjatda asosan funksional va UX namunasi sifatida ko‘rib chiqildi.

### 2.3. SWG Shop — Aviapark sahifasi

**Sahifa:** [SWG Shop — ТЦ Авиапарк](https://swgshop.uz/adresses/rossiya/moskva/tts-aviapark/)

Bu sahifa indoor wayfinding’dan ko‘ra filial/do‘kon manzili va lokatsiyasini ko‘rsatish (store locator) turiga yaqin. Uni savdo markazining ichki qavat navigatsiyasi bilan bir xil yechim deb qabul qilmaslik kerak.

**Biz oladigan xulosa:** filial manzili, aloqa va tashqi geografik lokatsiya foydali, lekin bu indoor qavatlar, yo‘laklar va qavatlararo marshrut grafigining o‘rnini bosa olmaydi.

---

## 3. Nega Mappedin’ni to‘liq tayyor mahsulot sifatida emas, namuna sifatida oldik?

Mappedin — professional indoor mapping platformasi. Uning rasmiy hujjatlarida:
- interaktiv 3D xaritalar;
- joy qidirish va kategoriyalar;
- turn-by-turn yo‘nalish;
- joy tafsilotlari;
- deep linking;
- responsive interfeys;
- ko‘p tillilik va accessibility imkoniyatlari bayon qilingan.

Rasmiy manbalar:
- [Mappedin Web overview](https://developer.mappedin.com/docs/enterprise-apps/mappedin-web/overview)
- [Mappedin SDK](https://www.mappedin.com/sdk/)
- [Mappedin indoor positioning](https://developer.mappedin.com/docs/enterprise-apps/mappedin-web/indoor-positioning)

Mappedin SDK’ning afzalligi — murakkab indoor geometriya, multi-level routing, rendering va ko‘plab chekka holatlarni tayyor platforma hal qiladi. Ammo mustaqil tizim yaratishning maqsadi xarita ma’lumotlari, admin workflow, biznes qoidalari va foydalanuvchi interfeysi ustidan o‘zimiz nazoratga ega bo‘lishdir.

**Qaror:** Mappedin’ning funksional darajasini maqsad sifatida olamiz, lekin dastlab ma’lumotlar modeli va xarita interfeysini o‘zimiz quramiz. Agar loyiha muddati, aniqlik yoki texnik murakkablik bunga imkon bermasa, Mappedin SDK yoki boshqa indoor mapping provayderini alohida tijoriy alternativ sifatida qayta baholash mumkin.

---

## 4. Nega aynan shu texnologiyalar?

### 4.1. Django REST Framework

Sabablari:
- Python asosida yagona backend.
- Django ORM orqali mall, floor, store va navigation ma’lumotlarini boshqarish.
- Django Admin bilan tezkor ichki boshqaruv paneli.
- DRF orqali React uchun API.
- Permission, authentication, validation va serializer’lar.
- Loyiha keyinchalik aksiyalar, tadbirlar, xizmatlar va boshqa modullarga kengayishi mumkin.

Django Admin dastlabki CRUD boshqaruviga yetadi. Lekin xarita ustida polygon chizish, tugun/qirra tahrirlash kabi ishlar uchun alohida React Map Editor kerak bo‘ladi.

### 4.2. PostgreSQL

Sabablari:
- relational ma’lumotlar o‘rtasidagi bog‘lanishlar aniq;
- foreign key va constraint’lar;
- JSONB orqali qo‘shimcha xususiyatlarni saqlash;
- transaction va indekslar;
- katta katalog va ko‘p foydalanuvchi bilan ishlash.

**PostGIS nega majburiy emas?** Indoor xarita SVG’ning lokal koordinatalarida ishlashi mumkin. Geografik longitude/latitude bo‘lmagan joyda PostGIS shart emas. Keyinchalik geometriya bo‘yicha fazoviy kesishish, masofa, murakkab poligon so‘rovlari yoki tashqi GIS bilan integratsiya kerak bo‘lsa qo‘shiladi.

### 4.3. React + TypeScript

Sabablari:
- xarita elementlarini interaktiv boshqarish;
- komponentlarga ajratish;
- do‘kon katalogi, qidiruv va xarita holatini birga boshqarish;
- TypeScript orqali API va geometriya turlarini tekshirish;
- mobil va desktop interfeysini yaratish.

### 4.4. Nega SVG?

SVG birinchi versiya uchun qulay:
- vektor bo‘lgani uchun zoom’da sifat yo‘qolmaydi;
- `path`, `polygon`, `rect` obyektlarini alohida tanlash mumkin;
- do‘kon shaklini rang bilan ajratish mumkin;
- marshrut chizig‘ini ustidan render qilish mumkin;
- har bir elementga database ID bog‘lash mumkin;
- Three.js’ga o‘tishdan oldin obyekt geometriyasi va ID’lar tayyor bo‘ladi.

SVG kamchiliklari:
- juda katta va murakkab SVG’da browser performance muammosi chiqishi mumkin;
- katta xaritalar uchun qatlamlarni bo‘lib yuklash va ko‘rinadigan obyektlarni optimallashtirish kerak;
- SVG upload xavfsizligi e’tibordan chetda qolmasligi kerak.

### 4.5. Nega NetworkX va Dijkstra?

Xarita chizmasi yo‘lning o‘zi emas. Foydalanuvchi faqat do‘konlar orasidagi to‘g‘ri chiziq bo‘ylab emas, yurish mumkin bo‘lgan yo‘laklardan borishi kerak.

Shuning uchun:
- chorraha, kirish, lift, eskalator — node;
- yo‘lak bo‘lagi — edge;
- masofa yoki vaqt — weight.

NetworkX weighted shortest path va Dijkstra algoritmini qo‘llab-quvvatlaydi. Birinchi versiyada Dijkstra sodda va yetarli. A* keyinroq koordinata heuristikasi bilan joriy qilinishi mumkin.

---

## 5. Bizning mustaqil tizimning afzalliklari

### 5.1. Ma’lumotlar ustidan nazorat

Do‘kon, qavat, kategoriya, geometriya va navigatsiya ma’lumotlari o‘z database’ingizda bo‘ladi. Tashqi xizmatning ma’lumotlar modeli yoki narx siyosatiga to‘liq bog‘lanib qolmaysiz.

### 5.2. Administratorning mustaqil ishlashi

Kontent operatori do‘kon nomi va ish vaqtini yangilaydi. Xarita muharriri do‘kon poligonini va yo‘lak grafigini tahrirlaydi. Administrator tekshiradi va nashr qiladi. Har bir kichik o‘zgarish uchun dasturchiga murojaat qilish shart bo‘lmaydi.

### 5.3. Xarita va katalogning yagona manbasi

Do‘konning nomi, qavati, kategoriyasi va xaritadagi shakli bir-biriga bog‘langan. Natijada katalogda o‘zgargan nom xarita panelida ham to‘g‘ri ko‘rinadi.

### 5.4. Kengaytirish imkoniyati

Keyinchalik quyidagilarni qo‘shish mumkin:
- 3D xarita;
- parking va avtomobil joyini topish;
- restoran va xizmatlar;
- aksiyalar va tadbirlar;
- kiosk rejimi;
- QR orqali mobil navigatsiya;
- indoor positioning;
- foydalanuvchi qidiruv statistikasi;
- bir nechta savdo markazini boshqarish.

### 5.5. Bosqichma-bosqich xarajat nazorati

Birinchi bosqichda SVG + Django + PostgreSQL bilan ishlaydigan MVP quriladi. 3D, beacon va real-time positioning kabi qimmat yoki murakkab komponentlar talab tasdiqlangandan keyin qo‘shiladi.

---

## 6. Kamchiliklar va risklar — qarorni real baholash

Mustaqil tizim bepul yoki oson degani emas. Quyidagi ishlar loyiha jamoasining zimmasida bo‘ladi:

1. **Chizmalarni raqamlashtirish:** DWG/PDF’dan toza SVG tayyorlash ko‘p qo‘l mehnatini talab qilishi mumkin.
2. **Navigatsiya grafigi:** har bir yo‘lak, burilish, eshik, lift va eskalatorni to‘g‘ri bog‘lash kerak.
3. **Indoor positioning:** foydalanuvchining haqiqiy joylashuvini avtomatik aniqlash alohida apparat/infratuzilma va test talab qiladi.
4. **Xarita yangiligi:** do‘kon ko‘chishi yoki yo‘lak yopilishi bo‘lsa, administrator ma’lumotni yangilashi kerak.
5. **3D ishlab chiqish:** model tayyorlash va browser’da samarali render qilish alohida ish.
6. **Accessibility:** lift, rampa, zinapoya va to‘siqlar haqida ishonchli ma’lumot kerak.

Shu sababli loyiha rejasida xarita geometriyasini tayyorlash va admin muharririga alohida vaqt ajratish kerak.

---

## 7. Alternativalar bilan taqqoslash

| Variant | Afzallik | Kamchilik | Qachon tanlanadi |
|---|---|---|---|
| O‘zimiz: Django + React + SVG | To‘liq nazorat, moslashuvchanlik, ma’lumotlar o‘zimizda | Xarita muharriri va routingni o‘zimiz quramiz | Uzoq muddatli mustaqil mahsulot |
| Mappedin SDK/Web | Tayyor indoor mapping, 3D, routing va boshqaruv vositalari | Tijoriy shartlar, provayderga bog‘liqlik, custom imkoniyatlarni tekshirish kerak | Tez ishga tushirish va professional indoor map zarur bo‘lsa |
| Oddiy Google/Yandex/MapLibre xaritasi | Tashqi lokatsiya va ko‘cha xaritasi uchun qulay | Savdo markazining ichki poligonlari va qavatlararo routing o‘z-o‘zidan mavjud emas | Savdo markazining tashqi manzilini ko‘rsatish |
| Faqat statik PNG/PDF | Tayyorlash oson | Do‘konlar bosilmaydi, qidiruv va routing cheklangan | Faqat oddiy ma’lumotnoma |

MapLibre GL JS vektor tile’lar asosida interaktiv geografik xarita ko‘rsatish uchun kuchli vosita. Lekin indoor mall floor plan uchun uning o‘zi ma’lumotlar modeli, do‘kon poligonlari va yo‘lak grafini yaratib bermaydi. Shu sababli ushbu loyiha MVP’ida SVG to‘g‘riroq boshlang‘ich tanlov.

---

## 8. Yakuniy qaror

**Qabul qilingan qaror:**
1. Backend — Django + Django REST Framework.
2. Database — PostgreSQL; PostGIS faqat fazoviy so‘rovlar ehtiyoji paydo bo‘lsa.
3. Frontend — React + TypeScript.
4. Birinchi xarita renderer’i — SVG.
5. Zoom/pan — `react-zoom-pan-pinch` yoki `@panzoom/panzoom`.
6. Routing — NetworkX + Dijkstra.
7. Admin boshqaruvi — Django Admin (asosiy CRUD) va alohida React Map Editor (geometriya va graf tahriri).
8. Xarita nashri — draft/preview/validation/publish workflow.
9. 3D — keyingi bosqichda Three.js.
10. Avtomatik joylashuv — faqat indoor positioning infratuzilmasi tasdiqlangandan keyin.

**Eng muhim tamoyil:** xarita — rasm emas, versiyalanadigan ma’lumotlar tizimi. Do‘kon katalogi, qavat geometriyasi va navigatsiya grafigi bir-biriga bog‘langan bo‘lishi kerak.

---

## 9. Foydalanilgan manbalar

### Savdo markazlari va amaliy namunalar

1. [The Dubai Mall — Store Directory](https://www.thedubaimall.com/en/store-directory) — katalog va interaktiv xaritaga kirish.
2. [The Dubai Mall — Visitor Services](https://www.thedubaimall.com/en/services) — raqamli xaritalar va tashrif buyuruvchi xizmatlari.
3. [Mappedin — The Dubai Mall Case Study](https://www.mappedin.com/resources/case-study/navigating-5m-sqft-of-premium-retail-space-at-the-dubai-mall/) — Dubai Mall web SDK, 3D xarita, mobil indoor positioning va analytics haqida.
4. [Mappedin — Dubai Mall Launch](https://www.mappedin.com/resources/news/mappedin-launches-its-indoor-mapping-solution-at-the-dubai-mall/) — Emaar va Mappedin hamkorligi haqida.
5. [Mall of the Emirates — Mall Map](https://www.malloftheemirates.com/en/map) — qavat, katalog, do‘kon kartasi, qidiruv, QR va yo‘nalish interfeysi bo‘yicha UX namuna.
6. [SWG Shop — Aviapark](https://swgshop.uz/adresses/rossiya/moskva/tts-aviapark/) — filial lokatsiyasi/store locator turidagi sahifa.

### Texnologik hujjatlar

7. [Mappedin Web Overview](https://developer.mappedin.com/docs/enterprise-apps/mappedin-web/overview) — Mappedin Web funksiyalari.
8. [Mappedin SDK](https://www.mappedin.com/sdk/) — SDK, qo‘llab-quvvatlanadigan platformalar va ma’lumot formati.
9. [Mappedin Indoor Positioning](https://developer.mappedin.com/docs/enterprise-apps/mappedin-web/indoor-positioning) — GPS cheklovlari va indoor positioning usullari.
10. [Django documentation](https://docs.djangoproject.com/)
11. [Django REST Framework](https://www.django-rest-framework.org/)
12. [PostgreSQL documentation](https://www.postgresql.org/docs/)
13. [PostGIS documentation](https://postgis.net/documentation/)
14. [React documentation](https://react.dev/)
15. [TypeScript documentation](https://www.typescriptlang.org/docs/)
16. [MapLibre GL JS](https://maplibre.org/maplibre-gl-js/docs/)
17. [NetworkX — Shortest Paths](https://networkx.org/documentation/stable/reference/algorithms/shortest_paths.html)
18. [NetworkX — Dijkstra](https://networkx.org/documentation/stable/reference/algorithms/shortest_paths/dijkstra.html)

**Manbalardan foydalanish eslatmasi:** savdo markazlari sahifalari funksional/UX namuna sifatida, Mappedin case study esa o‘zining Dubai Mall integratsiyasi bo‘yicha birlamchi texnik manba sifatida ishlatildi. Ochiq hujjatlarda tasdiqlanmagan texnologiyalar muayyan savdo markaziga nisbat berilmadi.
