# Savdo markazi xaritasi bilan ishlash — texnik loyiha hujjati

> **Hujjat maqsadi:** savdo markazining qavatlari, do‘konlari, xizmat nuqtalari va ichki yo‘laklarini boshqarish; xaritani veb-saytda interaktiv ko‘rsatish; administrator kiritgan o‘zgarishlarni xaritada aks ettirish; tashrif buyuruvchiga manzilgacha yo‘l ko‘rsatish.
>
> **Tavsiya etilgan yondashuv:** mustaqil indoor-map platformasi. Birinchi versiyada 2D SVG xarita va server tomonda marshrut hisoblash; keyingi bosqichda 3D va indoor positioning.

---

## 1. Loyiha doirasi va asosiy tushunchalar

Tizim oddiy rasmni ko‘rsatish bilan cheklanmaydi. Xarita — ma’lumotlar bazasidagi obyektlar va ularning geometriyasi bilan bog‘langan interfeys.

### 1.1. Tizim foydalanuvchilari

- **Tashrif buyuruvchi:** do‘kon qidiradi, kategoriya tanlaydi, do‘kon ma’lumotini ko‘radi, boshlanish va borish nuqtasini tanlab yo‘nalish oladi.
- **Kontent operatori:** do‘kon nomi, tavsifi, telefon, ish vaqti, kategoriya va logotipini yangilaydi.
- **Xarita muharriri:** qavat chizmasiga do‘kon poligonlari, kirish joylari, yo‘laklar, lift va eskalatorlarni joylashtiradi.
- **Administrator:** foydalanuvchilar va rollarni boshqaradi, o‘zgarishlarni tasdiqlaydi, xarita versiyasini nashr qiladi.
- **Tizim administratori:** server, zaxira nusxa, monitoring va xavfsizlikni boshqaradi.

### 1.2. Asosiy funksiyalar

1. Savdo markazlari va qavatlar ro‘yxati.
2. Har bir qavat uchun interaktiv 2D xarita.
3. Do‘konlar katalogi, kategoriya va qidiruv.
4. Do‘kon tanlanganda xaritada uning joyini ajratish.
5. Do‘kon tafsilotlari: nom, tavsif, rasm/logo, telefon, ish vaqti, qavat.
6. Xarita ustida zoom, pan va obyekt tanlash.
7. Boshlanish nuqtasi va manzilni tanlash.
8. Yo‘laklar bo‘ylab eng maqbul yo‘lni hisoblash.
9. Lift, eskalator va zinapoyalar orqali qavatlararo marshrut.
10. Administrator panelida xarita va katalogni boshqarish.
11. O‘zgarishlarni draft holatida saqlash, tekshirish va nashr qilish.
12. Qidiruv va marshrut statistikasi.
13. Mobil ekranlarga moslashuv va QR orqali xaritani ochish.

### 1.3. MVP va keyingi bosqichlar

**MVP — birinchi ishlaydigan versiya:**
- Bitta savdo markazi va uning qavatlari.
- SVG asosidagi 2D xarita.
- Do‘konlar va kategoriyalar katalogi.
- Qidiruv, filtr, do‘kon tafsiloti.
- Qavat almashtirish.
- Qo‘lda tanlangan boshlanish nuqtasidan marshrut.
- Administrator uchun do‘kon va xarita obyektlarini boshqarish.
- Audit log va xarita nashr qilish.

**2-bosqich:**
- Qavatlararo marshrut.
- Lift/eskalator/zina cheklovlari.
- Nogironlar aravachasi uchun mos marshrut.
- Ko‘p tillilik, aksiyalar va xizmat nuqtalari.
- Foydalanish statistikasi.

**3-bosqich:**
- Three.js orqali 3D ko‘rinish.
- Indoor positioning (BLE beacon, Wi-Fi yoki boshqa IPS provayderi).
- Real vaqt holatlari: yopiq yo‘lak, vaqtincha ishlamaydigan lift.
- Kiosk va mobil ilovaga mos API.

---

## 2. Tavsiya etiladigan texnologiyalar

### 2.1. Asosiy stack

| Qism | Texnologiya | Nima uchun |
|---|---|---|
| Backend | Python 3.12+ / Django | Ma’lumotlar modeli, biznes qoidalari, autentifikatsiya, admin |
| API | Django REST Framework | Frontend va backend o‘rtasida JSON API |
| Database | PostgreSQL | Ishonchli relational ma’lumotlar bazasi |
| Geometriya (ixtiyoriy) | PostGIS | Geometrik so‘rovlar, masofa va fazoviy tekshiruvlar kerak bo‘lsa |
| Frontend | React + TypeScript | Interaktiv foydalanuvchi interfeysi |
| Xarita renderi | SVG + React | Qavat rejasini aniq, yengil va interaktiv chizish |
| Xarita navigatsiyasi | Python NetworkX yoki maxsus graph service | Dijkstra/A* asosida marshrut |
| Pan/zoom | `@panzoom/panzoom` yoki `react-zoom-pan-pinch` | SVG/konteynerni kattalashtirish va siljitish |
| Server | Nginx + Gunicorn | Production HTTP server va reverse proxy |
| Background jobs | Celery + Redis (zarurat bo‘lsa) | Og‘ir import, xarita tekshiruvi, hisobot |
| API hujjatlari | drf-spectacular | OpenAPI / Swagger / ReDoc |
| Test | pytest, pytest-django, Playwright | Backend, API va browser testlari |

**Muhim tanlov:** savdo markazining ichki qavati geografik koordinatalarga ega bo‘lishi shart emas. SVG koordinatalari (`x`, `y`) lokal koordinata tizimida saqlanishi mumkin. Shu sababli MVP uchun PostGIS majburiy emas; oddiy PostgreSQL yetarli. Keyin fazoviy so‘rovlar zarur bo‘lsa PostGIS qo‘shiladi.

### 2.2. Frontend kutubxonalari

Tavsiya etiladigan paketlar:

```bash
npm install react-router-dom
npm install @tanstack/react-query
npm install axios
npm install zustand
npm install react-zoom-pan-pinch
npm install lucide-react
```

Development uchun:

```bash
npm install -D typescript
npm install -D vite
npm install -D eslint
npm install -D prettier
```

Vazifalari:
- `react-router-dom`: sahifalar va URL routing.
- `@tanstack/react-query`: API ma’lumotlarini olish, cache va qayta yangilash.
- `axios`: HTTP so‘rovlar.
- `zustand`: tanlangan qavat, do‘kon, qidiruv va marshrut holati.
- `react-zoom-pan-pinch`: xaritani zoom/pan qilish.
- `lucide-react`: interfeys ikonkalari.

**SVG bo‘yicha tavsiya:** xarita elementlarini React komponentlari sifatida yoki SVG ichidagi `path`, `polygon`, `rect` elementlari sifatida render qilish. Har bir do‘konning SVG elementiga barqaror `store_id` bog‘lanadi. Faqat xarita rasmi ustiga taxminiy marker qo‘yish bilan cheklanmaslik kerak.

### 2.3. Backend kutubxonalari

```bash
pip install django djangorestframework
pip install psycopg[binary]
pip install django-filter
pip install drf-spectacular
pip install pillow
pip install networkx
pip install django-cors-headers
pip install python-dotenv
```

Ixtiyoriy:
```bash
pip install celery redis
pip install pytest pytest-django
```

Vazifalari:
- `Django`: asosiy backend va admin panel.
- `djangorestframework`: REST API.
- `psycopg`: PostgreSQL driver.
- `django-filter`: kategoriya, qavat va status bo‘yicha filtr.
- `drf-spectacular`: API schema va Swagger/ReDoc.
- `Pillow`: do‘kon logotipi va rasmlarini qayta ishlash.
- `NetworkX`: yo‘l grafigi va shortest-path algoritmlari.
- `django-cors-headers`: frontend alohida origin’da ishlasa CORS.
- `Celery/Redis`: keyinchalik fon vazifalari.

Versiyalarni loyiha boshlanishida moslab, `requirements.txt` yoki `pyproject.toml` ichida pin qilish kerak. Har bir yangi versiyani production’ga test qilmasdan yangilamaslik lozim.

---

## 3. Yuqori darajadagi arxitektura

```text
Tashrif buyuruvchi / Admin
          |
          v
React + TypeScript
  - Store Directory
  - Interactive SVG Map
  - Floor Selector
  - Search / Filters
  - Route Panel
          |
          | HTTPS / JSON
          v
Django REST Framework
  - Stores API
  - Floors & Map API
  - Search API
  - Routing API
  - Admin / Permissions
          |
          v
PostgreSQL
  - Mall / Floor / Store
  - MapElement / Geometry
  - NavigationNode / Edge
  - MapVersion / AuditLog
          |
          v
NetworkX routing service
  - Graph validation
  - Dijkstra / A*
  - Accessibility constraints
```

Frontend hech qachon database’ga to‘g‘ridan-to‘g‘ri ulanmaydi. Barcha ma’lumotlar API orqali olinadi. Administrator ham xarita ma’lumotlarini API yoki himoyalangan admin interfeysi orqali o‘zgartiradi.

### 3.1. Backend modullari

Django loyihasini quyidagi app’larga ajratish mumkin:

```text
backend/
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── asgi.py
├── apps/
│   ├── malls/
│   ├── floors/
│   ├── stores/
│   ├── mapdata/
│   ├── navigation/
│   ├── accounts/
│   └── analytics/
├── media/
├── manage.py
└── requirements.txt
```

- `malls`: savdo markazining umumiy ma’lumotlari.
- `floors`: qavatlar va qavat tartibi.
- `stores`: do‘konlar, kategoriyalar, ish vaqti.
- `mapdata`: SVG fayllar, xarita obyektlari, versiyalar.
- `navigation`: tugunlar, qirralar, marshrut algoritmi.
- `accounts`: admin rollari va ruxsatlar.
- `analytics`: qidiruv va marshrut statistikasi.

### 3.2. Frontend tuzilishi

```text
frontend/
└── src/
    ├── app/
    ├── components/
    │   ├── map/
    │   │   ├── MallMap.tsx
    │   │   ├── MapViewport.tsx
    │   │   ├── MapStoreShape.tsx
    │   │   └── RouteLayer.tsx
    │   ├── floors/
    │   ├── search/
    │   └── store-details/
    ├── pages/
    │   ├── MallPage.tsx
    │   └── AdminPage.tsx
    ├── services/
    │   ├── api.ts
    │   ├── stores.ts
    │   └── navigation.ts
    ├── stores/
    ├── types/
    └── main.tsx
```

---

## 4. Database tuzilishi

Quyidagi model — MVP uchun tavsiya etilgan mantiqiy tuzilma. Maydonlar ishlab chiqish davomida aniqlashtirilishi mumkin.

### 4.1. Entity Relationship (ER) ko‘rinishi

```text
Mall 1 -------- N Floor
Mall 1 -------- N Category
Floor 1 ------- N Store
Category 1 ---- N Store
Floor 1 ------- N MapElement
Floor 1 ------- N NavigationNode
NavigationNode N ---- N NavigationNode (NavigationEdge orqali)
Store 1 ------- 0..1 MapElement (yoki map_element.store FK)
Mall 1 -------- N MapVersion
User 1 -------- N AuditLog
```

### 4.2. Asosiy jadvallar

#### `malls_mall`

| Maydon | Tip | Izoh |
|---|---|---|
| id | UUID / BigAutoField | Primary key |
| name | varchar(255) | Savdo markazi nomi |
| slug | varchar(255), unique | URL uchun |
| address | text | Manzil |
| timezone | varchar(64) | Masalan, Asia/Tashkent |
| is_active | boolean | Faollik |
| created_at | datetime | Yaratilgan vaqt |
| updated_at | datetime | Yangilangan vaqt |

#### `floors_floor`

| Maydon | Tip | Izoh |
|---|---|---|
| id | UUID / BigAutoField | Primary key |
| mall_id | FK Mall | Savdo markazi |
| name | varchar(100) | Ground, 1st Floor |
| code | varchar(30) | G, F1, F2 kabi |
| level_order | integer | Ko‘rsatish tartibi |
| map_width | integer | SVG koordinata kengligi |
| map_height | integer | SVG koordinata balandligi |
| map_file | file/path | SVG fayl manzili |
| is_active | boolean | Faollik |

`map_width` va `map_height` SVG `viewBox` bilan mos bo‘lishi kerak.

#### `stores_category`

| Maydon | Tip | Izoh |
|---|---|---|
| id | PK | ID |
| name | varchar(100) | Fashion, Food, Services |
| slug | unique | URL/filtr |
| icon | varchar(100), nullable | Icon nomi |
| sort_order | integer | Tartib |
| is_active | boolean | Faollik |

#### `stores_store`

| Maydon | Tip | Izoh |
|---|---|---|
| id | UUID / BigAutoField | Primary key |
| floor_id | FK Floor | Qavati |
| category_id | FK Category | Kategoriyasi |
| name | varchar(255) | Do‘kon nomi |
| slug | varchar(255) | URL uchun |
| unit_number | varchar(50) | Do‘kon raqami |
| description | text | Tavsif |
| phone | varchar(50) | Telefon |
| website | URL, nullable | Sayt |
| logo | image, nullable | Logo |
| opening_hours | JSON | Haftalik ish vaqti |
| status | choice | active, temporarily_closed, inactive |
| map_element_id | FK, nullable | Xarita shakli bilan bog‘lanish |
| created_at / updated_at | datetime | Audit uchun |

Do‘konning xaritadagi joylashuvi faqat bitta `x,y` nuqta bilan cheklanmasin. Do‘kon maydonini ko‘rsatish uchun `MapElement` ichida polygon geometriya saqlanadi. `x,y` esa marker/label joylashuvi uchun ishlatilishi mumkin.

#### `mapdata_mapelement`

| Maydon | Tip | Izoh |
|---|---|---|
| id | UUID / BigAutoField | ID |
| floor_id | FK Floor | Qavat |
| store_id | FK Store, nullable | Tegishli do‘kon |
| element_type | choice | store, corridor, entrance, lift, escalator, stairs, toilet, info_desk |
| geometry_type | choice | point, line, polygon |
| geometry | JSON | Lokal SVG koordinatalari |
| label | varchar(255), nullable | Xarita yorlig‘i |
| properties | JSON | Qo‘shimcha xususiyatlar |
| is_visible | boolean | Ko‘rinishi |
| is_active | boolean | Faollik |

Misol `geometry`:
```json
{
  "type": "Polygon",
  "coordinates": [
    [[120, 80], [220, 80], [220, 150], [120, 150], [120, 80]]
  ]
}
```

Bu koordinatalar geografik longitude/latitude emas, SVG `viewBox` ichidagi lokal koordinatalardir.

#### `navigation_navigationnode`

| Maydon | Tip | Izoh |
|---|---|---|
| id | UUID / BigAutoField | ID |
| floor_id | FK Floor | Qavat |
| x | float | SVG X koordinata |
| y | float | SVG Y koordinata |
| node_type | choice | corridor, junction, entrance, lift, escalator, stairs, store_entrance |
| related_element | FK MapElement, nullable | Tegishli obyekt |
| is_accessible | boolean | Aravacha uchun mosligi |
| is_active | boolean | Faollik |

#### `navigation_navigationedge`

| Maydon | Tip | Izoh |
|---|---|---|
| id | UUID / BigAutoField | ID |
| from_node_id | FK NavigationNode | Boshlanish |
| to_node_id | FK NavigationNode | Tugash |
| distance | float | Masofa |
| travel_cost | float | Hisoblash vazni |
| connector_type | choice | corridor, lift, escalator, stairs |
| is_bidirectional | boolean | Ikki yo‘nalish |
| is_accessible | boolean | Aravacha uchun mosligi |
| is_active | boolean | Yo‘l ochiqligi |

Lift va eskalator kabi qavatlararo obyektlar turli qavatlardagi tugunlarni bog‘laydi. Bunday tugunlar orasidagi qirra turi aniq saqlanishi kerak.

#### `mapdata_mapversion`

| Maydon | Tip | Izoh |
|---|---|---|
| id | UUID / BigAutoField | ID |
| mall_id | FK Mall | Savdo markazi |
| version | integer | Versiya raqami |
| status | choice | draft, published, archived |
| created_by | FK User | Kim yaratdi |
| published_by | FK User, nullable | Kim nashr qildi |
| created_at | datetime | Yaratilgan vaqt |
| published_at | datetime, nullable | Nashr vaqti |
| notes | text | O‘zgarish izohi |

#### `accounts` va `audit log`

Django `User` yoki custom user modeli asosida role/permission ishlatiladi. `AuditLog` jadvalida kim, qachon, qaysi obyektni, qanday o‘zgartirgani saqlanadi.

Audit maydonlari: `actor_id`, `action`, `object_type`, `object_id`, `before_data`, `after_data`, `created_at`.

### 4.3. Muhim database qoidalari

- Barcha do‘konlar ma’lum bir qavatga bog‘langan bo‘lishi kerak.
- Bir savdo markazi ichida qavat kodi takrorlanmasin.
- Do‘kon slug’i kerakli scope’da unique bo‘lsin.
- `NavigationEdge` tugunlari bir xil qavatda bo‘lishi shart emas — lift/eskalator orqali qavatlararo bog‘lanish mumkin.
- O‘chirishda tarixni yo‘qotmaslik uchun ko‘p obyektlarda `is_active`/status orqali arxivlash afzal.
- Xarita geometriyasi validatsiya qilinsin: koordinatalar qavatning `viewBox` chegarasidan chiqmasin.
- `Store` va `MapElement` orasidagi bog‘lanish yagona va izchil bo‘lsin.
- `opening_hours` uchun JSON format oldindan kelishilsin; timezone savdo markazi bo‘yicha belgilanadi.

---

## 5. Xarita faylini tayyorlash va koordinatalar

### 5.1. Kirish materiallari

Eng yaxshi manba — savdo markazining amaldagi arxitektura chizmasi. Quyidagi formatlar uchrashi mumkin:

- DWG/DXF: CAD chizmalari.
- PDF: eksport qilingan qavat rejasi.
- SVG: vektor xarita.
- PNG/JPG: raster rasm; boshlang‘ich prototip uchun ishlatish mumkin, lekin interaktiv do‘kon poligonlari alohida chiziladi.
- GLB/GLTF: keyingi 3D bosqich uchun.

Chizma egasi tomonidan foydalanish va qayta ishlash huquqi berilganini tekshirish kerak. Texnik chizma kelganda undagi keraksiz qatlamlar olib tashlanadi: o‘lcham chiziqlari, qurilish izohlari va tashrif buyuruvchiga kerak bo‘lmagan texnik belgilar.

### 5.2. SVG standartlari

Har bir qavat alohida SVG fayl bo‘lishi mumkin:

```xml
<svg viewBox="0 0 2000 1400" xmlns="http://www.w3.org/2000/svg">
  <g id="corridors">...</g>
  <g id="stores">...</g>
  <g id="facilities">...</g>
  <g id="labels">...</g>
</svg>
```

Tavsiya:
- `viewBox` o‘lchami doimiy bo‘lsin.
- Har bir do‘kon shakli `data-store-id` yoki barqaror ID bilan bog‘lansin.
- Yo‘lak, devor, xizmat nuqtasi va do‘kon qatlamlari ajratilsin.
- Ranglar CSS orqali boshqarilsin.
- SVG faylga noma’lum skriptlar kiritilmasin; upload qilingan SVG sanitizatsiya qilinsin.
- Har bir qavatning transform/scale qoidasi bir xil bo‘lsin.

### 5.3. Do‘kon shaklini xaritada belgilash

Xarita muharriri do‘konning poligonini chizadi yoki import qilingan SVG ichidagi shaklga `store_id` biriktiradi. Do‘konning markaziy label nuqtasi alohida saqlanishi mumkin.

**Tavsiya etilgan workflow:** avval SVG import, keyin xarita muharririda poligonlarni do‘kon yozuvlariga bog‘lash, so‘ng avtomatik validatsiya.

---

## 6. Indoor navigatsiya qanday ishlaydi?

### 6.1. Graph modeli

Navigatsiya SVG rasmining rangli chizig‘idan hisoblanmaydi. Yo‘laklar bo‘ylab tugunlar va ular orasidagi qirralardan iborat graf tuziladi.

- **Node (tugun):** chorraha, burilish, kirish, lift, eskalator, do‘kon eshigi.
- **Edge (qirra):** ikki tugun orasidagi yurish mumkin bo‘lgan yo‘l.
- **Weight (vazn):** masofa yoki vaqtga asoslangan qiymat.
- **Constraint (cheklov):** yopiq yo‘l, faqat xodimlar uchun, zinadan foydalanmaslik va hokazo.

### 6.2. Marshrut hisoblash

MVP uchun Dijkstra algoritmi yetarli. U musbat yoki nol bo‘lmagan manfiy bo‘lmagan vaznlar bilan ishlaydi. Keyinchalik katta graf yoki maxsus heuristika kerak bo‘lsa A* ko‘rib chiqiladi.

Marshrut vazni faqat geometrik masofa bo‘lishi shart emas:
- masofa;
- lift kutishiga taxminiy qo‘shimcha xarajat;
- eskalator yo‘nalishi;
- zinadan foydalanish taqiqi;
- vaqtincha yopilgan yo‘lak.

### 6.3. Qavatlararo marshrut

Har bir lift/eskalator/zina uchun qavatlararo tugunlar yaratiladi. Masalan, Ground qavatdagi lift tuguni 1-qavatdagi lift tuguni bilan `connector_type=lift` qirrasi orqali bog‘lanadi.

Marshrut natijasi:
- qadamlar ketma-ketligi;
- qavatlar bo‘yicha segmentlar;
- xaritada chiziladigan koordinatalar;
- umumiy masofa;
- taxminiy vaqt;
- ko‘rsatmalar: “chapga buriling”, “liftga boring”, “1-qavatga chiqing”.

**Eslatma:** oddiy web xarita foydalanuvchining bino ichidagi haqiqiy joylashuvini o‘z-o‘zidan bilmaydi. MVP’da foydalanuvchi boshlanish nuqtasini qo‘lda tanlaydi. Avtomatik “siz shu yerdasiz” funksiyasi uchun BLE beacon, Wi-Fi, QR check-in yoki boshqa indoor positioning infratuzilmasi kerak.

---

## 7. API dizayni

API versiyalangan bo‘lsin: `/api/v1/`.

| Method | Endpoint | Vazifasi |
|---|---|---|
| GET | `/api/v1/malls/` | Savdo markazlari |
| GET | `/api/v1/malls/{id}/` | Bitta savdo markazi |
| GET | `/api/v1/malls/{id}/floors/` | Qavatlar |
| GET | `/api/v1/floors/{id}/map/` | Qavat xaritasi va obyektlar |
| GET | `/api/v1/categories/` | Kategoriyalar |
| GET | `/api/v1/stores/` | Do‘konlar |
| GET | `/api/v1/stores/{id}/` | Do‘kon tafsiloti |
| GET | `/api/v1/stores/?search=coffee` | Qidiruv |
| GET | `/api/v1/stores/?floor=2&category=food` | Filtr |
| POST | `/api/v1/navigation/routes/` | Marshrut hisoblash |
| POST | `/api/v1/admin/map-import/` | Xarita importi |
| POST | `/api/v1/admin/map-versions/{id}/publish/` | Xarita versiyasini nashr qilish |

Marshrut so‘rovi namunasi:
```json
{
  "mall_id": "mall-uuid",
  "start_node_id": "node-uuid-1",
  "destination_store_id": "store-uuid-25",
  "preferences": {
    "wheelchair_accessible": false,
    "avoid_stairs": false
  }
}
```

Javobda `route_segments`, `floor_id`, `coordinates`, `distance_meters`, `estimated_minutes` va `instructions` qaytariladi.

API xatolari standart formatda bo‘lsin: `code`, `message`, `details`. Qidiruvda pagination qo‘llansin.

---

## 8. Administratorlar tizimdan qanday foydalanadi?

### 8.1. Rollar va ruxsatlar

| Amal | Superadmin | Xarita muharriri | Kontent operatori |
|---|---:|---:|---:|
| Foydalanuvchi/rol boshqarish | Ha | Yo‘q | Yo‘q |
| Mall va qavat yaratish | Ha | Ruxsatga qarab | Yo‘q |
| SVG import qilish | Ha | Ha | Yo‘q |
| Do‘kon poligonini belgilash | Ha | Ha | Yo‘q |
| Do‘kon ma’lumotini tahrirlash | Ha | Ixtiyoriy | Ha |
| Yo‘l tugunlari/qirralarini tahrirlash | Ha | Ha | Yo‘q |
| Xarita versiyasini nashr qilish | Ha | Tasdiq bilan | Yo‘q |
| Audit log ko‘rish | Ha | Cheklangan | O‘z amallari |

### 8.2. Administrator ish jarayoni

1. Admin tizimga login qiladi.
2. Savdo markazini tanlaydi.
3. Qavatlar ro‘yxatini ochadi.
4. Yangi qavat qo‘shadi yoki mavjud qavatni tahrirlaydi.
5. SVG chizmani yuklaydi.
6. Xarita muharririda do‘kon maydonlarini chizadi yoki mavjud shakllarni do‘konlarga bog‘laydi.
7. Do‘konlarni katalogga qo‘shadi: nom, kategoriya, logo, ish vaqti, telefon.
8. Navigatsiya tugunlari va yo‘lak qirralarini tekshiradi.
9. “Preview” rejimida xaritani foydalanuvchi sifatida ko‘radi.
10. Validatsiya xatolarini tuzatadi.
11. Xarita versiyasini nashr qiladi.
12. Tizim yangi versiyani foydalanuvchilarga ko‘rsatadi va audit log yozadi.

### 8.3. Xarita muharriri interfeysi

Admin xarita muharririda quyidagilar bo‘lishi kerak:
- SVG canvas;
- qavat tanlagich;
- obyekt yaratish: do‘kon, yo‘lak, kirish, lift, eskalator, hojatxona, info desk;
- polygon/line/point chizish;
- obyektni ko‘chirish va o‘lchamini o‘zgartirish;
- do‘kon yozuviga bog‘lash;
- undo/redo;
- saqlash va preview;
- marshrut grafigini tekshirish;
- draft/publish.

Birinchi versiyada to‘liq CAD darajasidagi muharrir yaratish shart emas. Admin oddiy polygon chizishi va do‘konni bog‘lashi uchun yetarli funksiyalar bilan boshlash mumkin.

### 8.4. Xaritani avtomatik yangilash

“Avtomatik yangilanish” quyidagicha ishlaydi:
- admin o‘zgarishni draft sifatida saqlaydi;
- backend validatsiya qiladi;
- tasdiqlangan versiya `published` qilinadi;
- frontend API’dan yangi `map_version` oladi;
- cache yangi versiya ID’si bilan yangilanadi;
- foydalanuvchi keyingi yuklashda yangi xaritani ko‘radi.

Bu real-time degani har bir klaviatura bosilishi darhol ommaga chiqadi degani emas. Production’da draft va publish bosqichi bo‘lishi kerak. Zarur bo‘lsa WebSocket/SSE orqali “yangi xarita versiyasi chiqdi” xabari yuboriladi.

---

## 9. Tashrif buyuruvchi interfeysi

Tavsiya etiladigan desktop layout:

```text
+-------------------+--------------------------------------+
| Search            |                                      |
| Categories        |          INTERACTIVE MAP             |
| Store results     |                                      |
|                   |                         Floor list  |
|                   |                                      |
+-------------------+--------------------------------------+
| Selected store / route instructions / details            |
+----------------------------------------------------------+
```

Mobil qurilmada:
- qidiruv yuqorida;
- xarita asosiy maydonda;
- qavatlar tugmalari xarita ustida;
- do‘kon tafsiloti pastdan ochiladigan panelda;
- marshrut ko‘rsatmalari xarita ostida.

Do‘kon kartasida:
- nomi va logotipi;
- kategoriya;
- qavat va unit raqami;
- ish vaqti;
- “Xaritada ko‘rsatish”;
- “Yo‘l ko‘rsatish”.

---

## 10. Xavfsizlik va ishonchlilik

1. Admin endpointlari autentifikatsiya va role-based permission bilan himoyalansin.
2. Oddiy foydalanuvchi xarita yoki do‘kon ma’lumotlarini o‘zgartira olmasin.
3. SVG upload fayllari MIME/type, hajm va mazmun bo‘yicha tekshirilsin; script va xavfli elementlar olib tashlansin.
4. Rasm va SVG fayllari static/media storage’da saqlansin.
5. API rate limiting va pagination qo‘llansin.
6. HTTPS majburiy bo‘lsin.
7. Admin amallari audit log’ga yozilsin.
8. Database va media fayllari zaxira nusxasi olinsin.
9. Xarita versiyasi nashridan oldin graph connectivity tekshirilsin.
10. Yopiq yo‘lak yoki ishlamaydigan lift marshrutdan chiqarilsin.
11. Foydalanuvchi ma’lumotlari keragidan ortiq yig‘ilmasin; analytics anonimlashtirilsin.

### Xarita nashridan oldingi validatsiya

- Har bir faol do‘konning qavati bormi?
- Har bir xarita do‘koni haqiqiy do‘kon yozuviga bog‘langanmi?
- Poligon koordinatalari xarita chegarasidan chiqmaganmi?
- Har bir qavatda kirish/yo‘lak tugunlari bormi?
- Navigatsiya grafigida uzilib qolgan tugunlar bormi?
- Lift/eskalator qavatlararo to‘g‘ri bog‘langanmi?
- Faol do‘konga boradigan yo‘l mavjudmi?
- SVG ichida xavfli script/elementlar yo‘qmi?

---

## 11. Testlash rejasi

### Backend
- Model va constraint testlari.
- API permission testlari.
- Qidiruv va filtr testlari.
- Xarita versiyasini publish qilish testlari.
- Marshrut topiladigan va topilmaydigan holatlar.
- Nogironlar aravachasi uchun cheklovlar.
- Qavatlararo lift marshruti.

### Frontend
- SVG xarita to‘g‘ri render bo‘lishi.
- Zoom/pan mobil va desktop’da ishlashi.
- Do‘kon bosilganda to‘g‘ri ma’lumot ochilishi.
- Qavat almashtirilganda tegishli xarita yuklanishi.
- Marshrut chizig‘i kerakli qavatda ko‘rinishi.
- API xatosida foydalanuvchiga tushunarli xabar chiqishi.

### E2E
Playwright orqali quyidagi ssenariy:
1. Foydalanuvchi xarita sahifasini ochadi.
2. “Coffee” deb qidiradi.
3. Natijadan do‘konni tanlaydi.
4. Qavat avtomatik o‘zgaradi.
5. “Yo‘l ko‘rsatish”ni bosadi.
6. Marshrut xaritada ko‘rinadi.

Admin ssenariysi:
1. Admin login qiladi.
2. Do‘kon nomini o‘zgartiradi.
3. Draft saqlaydi.
4. Preview qiladi.
5. Publish qiladi.
6. Ommaviy xaritada yangi nom chiqishini tekshiradi.

---

## 12. Ishlab chiqish bosqichlari va natijalar

| Bosqich | Ishlar | Natija |
|---|---|---|
| 0. Tahlil | Chizma, qavat, do‘konlar, talablar | Tasdiqlangan ma’lumotlar |
| 1. Foundation | Django, DRF, PostgreSQL, React | Ishlaydigan loyiha skeleti |
| 2. Data model | Mall, Floor, Store, Category | Katalog API |
| 3. SVG map | Import, viewBox, store shape | 2D interaktiv xarita |
| 4. Public UI | Qidiruv, filtr, tafsilot | Foydalanuvchi xaritasi |
| 5. Admin | Rollar, muharrir, draft/publish | Mustaqil boshqaruv |
| 6. Routing | Graph, Dijkstra, qavatlararo connector | Ichki navigatsiya |
| 7. Hardening | Test, xavfsizlik, monitoring, backup | Production’ga tayyor tizim |
| 8. Advanced | 3D, IPS, analytics | Kengaytirilgan platforma |

### Ishni boshlash uchun kerak bo‘ladigan materiallar

- Savdo markazining har bir qavat bo‘yicha amaldagi chizmasi.
- Do‘konlar ro‘yxati va ularning qavat/raqamlari.
- Kirish, lift, eskalator, zina va xizmat nuqtalari ro‘yxati.
- Xarita ma’lumotlarini raqamlashtirishga ruxsat.
- Xarita interfeysi uchun til va brend talablari.

**Tavsiya:** birinchi sprintda 3D yoki avtomatik joylashuvni boshlamang. Avval bitta qavatni SVG formatga tayyorlab, 10–20 ta do‘konni bog‘lab, qidiruv va do‘kon tanlashni to‘liq ishlating. Shu kichik prototip koordinata modeli, admin workflow va API dizaynini tekshiradi.

---

## 13. Rasmiy texnik manbalar

- [Django documentation](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [PostgreSQL documentation](https://www.postgresql.org/docs/)
- [PostGIS documentation](https://postgis.net/documentation/)
- [React documentation](https://react.dev/)
- [TypeScript documentation](https://www.typescriptlang.org/docs/)
- [NetworkX shortest paths](https://networkx.org/documentation/stable/reference/algorithms/shortest_paths.html)
- [Mappedin Web overview](https://developer.mappedin.com/docs/enterprise-apps/mappedin-web/overview)
- [MapLibre GL JS documentation](https://maplibre.org/maplibre-gl-js/docs/)

