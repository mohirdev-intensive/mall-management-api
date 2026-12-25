# Admin panel yo‘riqnomasi

Markaz admini va ijarachilar (do‘kon egalari) uchun. Versiya 0.14.0. Kod o‘zgarsa, shu fayl ham yangilanadi.

| Rol | Kirish manzili | Nima uchun |
|---|---|---|
| Superuser (texnik mas’ul) | `/admin/` | hamma narsa |
| Markaz admini | `/admin/` | savdo markazi: qavatlar, do‘kon ochish, yangiliklar |
| Ijarachi | `/tenant/` | faqat o‘z do‘koni: mahsulot, aksiya, buyurtma |

Manzil oldiga server nomi qo‘yiladi, lokalda `http://localhost:8000/admin/`. Xaridor bu panellarga kira olmaydi.

## 1. Ikki bosqichli kirish (2FA)

Kirish uchun parol va telefondagi ilovada chiqadigan 6 xonali kod kerak. Parolni bilgan begona odam telefoningizsiz kira olmaydi.

**Birinchi marta**

1. Telefonga Google Authenticator yoki Microsoft Authenticator o‘rnating.
2. `/admin/` (ijarachi: `/tenant/`) ga login va parol bilan kiring. QR kod chiqadi.
3. Ilovada **+** → **QR kodni skanerlash**.
4. Ilova ko‘rsatgan 6 xonali kodni sahifaga yozib, **Tasdiqlash** ni bosing.

Hisob berilgach, birinchi kirishni darrov o‘zingiz bajaring: QR kod ulanmagan hisobda parolni bilgan har kimga ko‘rinadi.

**Keyingi safar:** login, parol, keyin ilovadagi kod. Kod 30 soniyada almashadi.

| Muammo | Nima qilish kerak |
|---|---|
| “Kod xato” | Yangi kodni kuting. Telefon vaqti avtomatik bo‘lsin (Sozlamalar → Sana va vaqt) |
| “Juda ko‘p urinish” | Biroz kuting: har xato urinishdan keyin kutish uzayadi |
| Telefon yo‘qoldi yoki almashdi | Superuser: `/admin/` → **TOTP devices** → odamni tanlab o‘chiradi. Keyingi kirishda yangi QR chiqadi |
| Superuserning telefoni yo‘qoldi | Serverda: `docker compose exec web python manage.py reset_2fa <login>` |

## 2. Markaz admini (`/admin/`)

| Funksiya | Qayerda | Qanday ishlatiladi | Cheklov |
|---|---|---|---|
| Markaz ma’lumoti | Malls | Nom va manzil (4 tilda), telefon, ish vaqti, koordinata, sayt, Instagram; pastda rasm va videolar | |
| Yangilik | News → Add | Sarlavha va matn (uz-lat, ru majburiy), rasm, `published at` vaqtidan boshlab saytda | |
| Qavat va xarita | Floors | Raqam, nom, SVG xarita, rasmlar; `is published` belgisi bilan saytda chiqadi | Xarita talablari: `docs/chizma_talablari.md`. Chizmada yo‘q `zone id` bo‘lsa sariq ogohlantirish chiqadi |
| Bo‘sh joylar | Spaces → Add | Qavat, `zone id` (xaritadagi maydon), holat (ijaraga / tez orada / ta’mirda), maydon m², telefon (bo‘sh bo‘lsa markaz telefoni) | Nashr qilingan do‘kon turgan joy saqlanmaydi. Ijarachi ko‘rmaydi |
| Tanlangan do‘kon | Shops → do‘kon → `featured` | Saytda ajratib ko‘rsatiladigan do‘konlar | Ijarachi buni o‘zgartira olmaydi |
| Kategoriya | Categories | Nom (4 tilda), slug, tartib | |
| Do‘kon ochish | Shops → Add | Nom, qavat, `zone id` (xaritadagi maydon), kategoriya, ijarachi. Do‘kon qoralama bo‘lib ochiladi | Matn, rasm va nashr qilishni ijarachi qiladi |
| Ijarani boshqarish | Shops → do‘kon | Qavat, maydon, kategoriya, ijarachilar; `is active` ni o‘chirsa do‘kon saytdan yo‘qoladi | Do‘kon nomini keyin o‘zgartira olmaydi |
| Ijarachi hisobi | Users → Add | Login va parol bering. Yangi hisob har doim ijarachi bo‘ladi | Xaridor va boshqa adminlarni ko‘rmaydi |
| Hisobni bloklash | Users → hisob | `active` belgisini olib tashlang | |
| Markaz videolari (Instagram) | Instagram posts → Add | Havola (`https://instagram.com/...`), turi, sarlavha, muqova (5 MB gacha), tartib | Do‘kon postlarini ko‘rmaydi |
| Markaz haqidagi fikrlar | Commentaries | `is hidden` bilan yashiradi | O‘chirmaydi, o‘zgartirmaydi; do‘kon fikrlarini ko‘rmaydi |
| Xaridor xabarlari tarixi | Support messages | Ko‘rish | Javob botda beriladi (4-bo‘lim) |

Markaz admini mahsulot, narx, aksiya va buyurtmalarni ko‘rmaydi va o‘zgartirmaydi.

## 3. Ijarachi (`/tenant/`)

| Funksiya | Qayerda | Qanday ishlatiladi | Cheklov |
|---|---|---|---|
| Do‘kon sahifasi | Shops → do‘koningiz | Tavsif, telefon, Telegram, ish vaqti, rasm, video; `status` = Published bo‘lsa saytda | Qavat, maydon, kategoriyani markaz belgilaydi |
| Mahsulot va xizmat | Items | Nom (4 tilda), narx turi, narx, soni, mavjudligi, video | Faqat o‘z do‘koni |
| Aksiya | Promotions → Add | Sarlavha, banner, chegirma, boshlanish va tugash vaqti, mahsulotlar. Darhol saytda chiqadi | Telegram kanalga chiqarish botda tasdiqlanadi |
| Instagram post va video | Instagram posts (yoki do‘kon sahifasi pastida) | Havola, turi, sarlavha, muqova (5 MB gacha) | Faqat Instagram havolasi |
| Buyurtmalar | Orders | Xaridor telefonini ko‘rib bog‘lanadi, `status` ni o‘zgartiradi | Summa va tarkib o‘zgarmaydi; to‘lov do‘konda |
| Fikrlarga javob | Commentaries | `reply` ga javob yozadi; nomaqbul fikr uchun `complaint` ga sabab yozadi | Yashira olmaydi va o‘chirmaydi; shikoyatni superuser ko‘radi |

**Mahsulot rasmi:** Items → mahsulot → `image` (5 MB gacha).

**Yangi fikr:** do‘koningiz yoki mahsulotingizga fikr yozilsa, Telegram bog‘langan bo‘lsa bot xabar beradi.
«⚠️ Shikoyat qilish» tugmasini bosib, sababni javob qilib yozing. Fikrni faqat superuser yashiradi.

## 4. Telegram bot

**Xaridor parolni unutsa:** `https://t.me/<bot>?start=reset` havolasini ochib, o‘z kontaktini yuboradi va kod oladi. Admin aralashishi shart emas. Ijarachi va admin parollari bu yo‘l bilan tiklanmaydi.

Bog‘lash (har kim o‘zi): panelga kiring → **📱 Telegramni bog‘lash** → tugmani bosing → botda **Start** → bot yuborgan 6 xonali kodni sahifaga yozing.

| Rol | Buyruq yoki amal | Natija |
|---|---|---|
| Ijarachi | Yangi buyurtma xabaridagi tugmalar | Qabul qilish yoki bekor qilish (bekor qilish ikki marta so‘raladi) |
| Ijarachi | `/promos` | Kanalga chiqishni kutayotgan aksiyalar: chiqarish yoki rad etish |
| Ijarachi | `/report` | Bugungi buyurtmalar hisoboti |
| Markaz admini | `/news matn` | Ko‘rib chiqib, tugma bilan kanalga yuboradi |
| Markaz admini | Xaridor xabariga **Reply** | Javob xaridorga boradi |

Kanalga yuborish uchun serverda `TELEGRAM_CHANNEL_ID` sozlangan va bot kanal admini bo‘lishi kerak.

## 5. Superuser (`/admin/`)

| Funksiya | Qayerda | Qanday ishlatiladi |
|---|---|---|
| Hamma bo‘limlar | `/admin/` | Markaz adminining barcha amallari va do‘konning barcha maydonlari |
| Admin va ijarachi hisoblari | Users | `role` tanlaydi (admin, tenant, customer) |
| 2FA ni tiklash | TOTP devices | Qurilmani o‘chiradi |
| Shikoyat qilingan fikrlar | Commentaries → `complaint` filtri | Sababni ko‘rib, `is hidden` bilan yashiradi |
| Yuborilmagan xabarlar | Notifications → status Failed | Sababi `last error` da |
| Birinchi superuser | Serverda | `docker compose exec web python manage.py createsuperuser` |
