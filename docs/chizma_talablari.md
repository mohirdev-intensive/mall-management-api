# Qavat chizmalari: talablar (import qilishdan oldin)

> Kim tayyorlaydi: buyurtmachi (OPEN_QUESTIONS #23 — qavat chizmalari va do'kon poligonlari).
> Kim yuklaydi: markaz admini, Django admin orqali (`/admin/`, Floor → "Map SVG").
> Maqsad: chizma yuklanishidan oldin tekshirish, shunda import xatosiz o'tadi.
> Tizim tekshiruvi kodda bor (`core/svg_validation.py`). Do'kon id'si tekshiruvi hali qo'shilmagan (3-bo'limga qarang).

## 1. Format

- **Asosiy format: SVG** (bitta fayl = bitta qavat). Fayl hajmi 2 MB dan oshmasin.
- DWG yoki PDF bo'lsa, avval SVG ga aylantiriladi (masalan, AutoCAD → "Export → SVG" yoki Inkscape). Aylantirilgan SVG ni dasturchiga yoki admin tekshirishiga bering. Asl DWG ni saqlab qo'ying.
- Fayl nomi: `qavat-1.svg`, `qavat-2.svg` (qavat raqami bilan).
- Ildiz elementi `<svg>` bo'lsin. `viewBox` atributi majburiy (xarita to'g'ri o'lchamda ko'rinishi uchun).

## 2. Ruxsat etilmagan narsalar (tizim rad etadi)

Tizim (`svg_validation.py`) quyidagilarni rad etadi, chunki ular saytda kod ishga tushirishi mumkin (XSS xavfi):

- Elementlar: `script`, `foreignObject`, `iframe`, `object`, `embed`, `use`, `animate`, `set`
- `onclick`, `onload` va boshqa `on...` hodisa atributlari
- `javascript:` so'zi bor har qanday qiymat
- Tashqi havola: `href="https://..."` (faqat `href="#id"` ruxsat)

Tekshiruvdan oldin chizmani Inkscape yoki AutoCAD da shu elementlardan tozalang.

## 3. Do'konlar (eng muhim qism)

Har bir do'kon chizmada **bitta shakl** bo'lishi kerak (to'rtburchak, ko'pburchak yoki yo'l):

- Shaklga **`id`** beriladi. Masalan: `id="shop-kiyim-07"`.
- Shu `id` Django admin'dagi do'kon maydoni **"Zone ID"** ga yoziladi (bir xil bo'lishi shart).
- `id` faqat lotin harflari, raqam, tire yoki pastki chiziq: `a-z`, `0-9`, `-`, `_`. Probel, o'zbekcha harf va maxsus belgi yo'q.
- Bitta qavatda `id` lar **takrorlanmasin**. Har do'konning o'z id'si bo'lsin.
- `id` matn (text) elementiga emas, **shaklning o'ziga** beriladi. Matn bosilmaydi, xarita uni tanimaydi.
- Do'kon shakli yopiq bo'lsin (fill bilan), shunda bosish ishlaydi.
- Do'kon nomi matn sifatida qo'yilishi mumkin, lekin nomi bilan bog'lash `id` orqali bo'ladi. Nom tilga qarab chiqmaydi, shuning uchun matn o'rniga raqam yoki kod (masalan, "07") qo'ying.

Misol:

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 800">
  <rect id="shop-kiyim-07" x="100" y="100" width="200" height="150" fill="#dfe7f2" />
  <text x="150" y="180">07</text>
  <rect id="yo-lak-1" x="300" y="100" width="50" height="600" fill="#f4f4f4" />
</svg>
```

Yo'lak va ustunlar `id` siz bo'lishi mumkin: ular bosilmaydi.

## 4. Chizma tozaligi

- Birlik: piksel yoki millimetr, lekin **bitta** birlik. Chizma masshtabi bir qavat ichida bir xil.
- Qavatdagi barcha do'konlar bitta chizmada. Alohida fayl yo'q.
- Qatlamlar (layer) ichida ortiqcha chiziqlar (o'lcham chiziqlari, yordamchi chiziqlar, eski qatlamlar) o'chirilsin. Fayl yengil bo'lsin.
- Rasm (`<image>`) ichiga joylangan bitmap chizma bo'lmasin. Faqat vektor shakllar.

## 5. Qavat rasmlari (fotolar)

- Format: JPG yoki PNG.
- Har bir rasm 5 MB dan oshmasin. (ASSUMPTION: bu hajm bilan sayt tez ochiladi. Buyurtmachi tasdiqlaydi.)
- Rasm tavsifi (description) 4 tilda kiritiladi (OPEN #20: demo uchun majburiy).

## 6. Yuklashdan oldin tekshirish ro'yxati

- [ ] Fayl SVG, 2 MB dan kichik
- [ ] Ildizda `<svg>` va `viewBox` bor
- [ ] 2-bo'limdagi taqiqlangan element yo'q
- [ ] Har do'kon shakli bitta `id` ga ega, id lotin harf va raqam bilan
- [ ] Qavatda id lar takrorlanmaydi
- [ ] Admin'dagi do'konlarning "Zone ID" maydoni chizmadagi id bilan bir xil
- [ ] Chizmani brauzerda ochib ko'rildi: do'kon bosilganda rang o'zgaradi (xarita sahifasida)

## 7. Ochiq masalalar (dasturchi tomonidan qo'shiladi)

- **Do'kon id tekshiruvi yo'q.** Hozir admin "Zone ID" ga istalgan matn yozishi mumkin, va chizmada mavjudligi tekshirilmaydi. Tuzatish: chizma yuklanganda, shu qavatdagi har bir do'konning `zone_id` i SVG ichida bor-yo'qligini tekshirish va topilmasa ogohlantirish. **Tuzatildi (0.17.0):** yangi chizma saqlanganda topilmagan `zone_id` lar haqida ogohlantirish chiqadi (bo'sh joylar ham tekshiriladi).
- **Bitta qavatda bir xil Zone ID** ikki do'konga berilsa, tekshiruv yo'q. Tuzatish: bir qavatda `zone_id` takrorlanmasligi (model cheklovi).
