# Portfolio: Savdo markazi portali

> Bu faylni **o'zingiz** yozasiz. AI faqat savol beradi va matnni silliqlashga yordam beradi.
> Ish beruvchi "nima qurdingiz?" emas, "**nimani o'rgandingiz va qanday fikrlaysiz?**" deb qiziqadi.

## 1. Bir jumlada
Portal mijozlarga savdo markazini topish, undagi do'konlar va xizmatlar haqida ma'lumot olish
(qaysi qavatda joylashgani, ish vaqti, qanday mahsulot yoki xizmat taklif qilishi), markaz va
do'konlar bilan bog'lanish hamda mahsulot xarid qilish imkonini beradi. Hozircha mahsulot savatga
qo'shiladi va buyurtma beriladi, to'lov va yetkazib berish esa adminlar bilan aloqa orqali kelishiladi.

## 2. Havolalar
- Jonli sayt: https://mall.linux1.uz
- Repo: https://github.com/mohirdev-intensive/mall-management-api
- Dizayn (Figma va h.k.): https://www.figma.com/design/pYO1gIj8yiKTB5j2qH5cH2

## 3. Mening rolim va jarayon
Kodning hammasini AI yozdi, men qarorlarni qabul qildim va test qildim.

- Loyiha dizaynini Dubai Mall'ga o'xshatib yaratishni belgiladim.
- Savdo markazining chizmalari yo'q edi. Deploydan keyin nimadir ko'rsatish va barcha
  endpointlarni ishlatib ko'rish uchun demo xarita va chizmalar kerak bo'ldi.
- Admin paneldan chizma yuklashda muammo bo'lmasligi uchun talablar hujjati
  (`docs/chizma_talablari.md`) yaratildi.

## 4. Texnik qarorlar
| Qaror | Nima tanladim | Nega | Muqobil |
|---|---|---|---|
| Ishga tushirish | Docker | Localda va serverda bir xil ishlaydi | |
| Branchlar va CI | `main` ga faqat testdan o'tgan o'zgarishlar GitHub orqali merge qilinadi, `prod` ga faqat `main` dan pull request ochiladi, server faqat `prod` dan `git pull` qiladi | Serverga xato kod yuborilishining oldini olish | |
| Loyiha tuzilishi va hosting | `src/frontend` va `src/backend` alohida; frontend Netlify'da, backend DigitalOcean serverida | Frontend va backend bitta hostingda tursa qimmatga tushadi. Backend Docker yordamida ishlagani uchun bepul hostinglarda muammo bo'lishi mumkin edi | Bepul hosting (backend uchun) |

Batafsil: `docs/decisions.md`

## 5. Nimani o'rgandim (eng muhim bo'lim)
> `ai-log/LEARNING.md` dan eng muhim 3–5 tasini tanlang va o'z so'zlaringiz bilan yozing.

1. **Ikki bosqichli tasdiqlash (2FA)**: oldin uning kodi qanday tuzilishini bilmasdim va murakkab deb
   o'ylardim. Endi ancha tushundim: Django uchun tayyor kutubxona (`django-otp`) bor ekan.
2. **Terminalda Claude va remote control**: Claude'ni terminalda ishga tushirib, telefondan buyruq
   berish ishimni ancha yengillashtirdi. Loyihaning ko'p qismi shunday olib borildi.
3. **Dizayndan kodgacha bitta joyda**: oldin dizaynni Stitch'da chizdirardim, keyin Figma'ga
   o'tkazib, biror AI yordamida React'da qayta yozdirardim. Claude bilan hammasi bitta joyda bo'ldi.

## 6. AI bilan qanday ishladim
- Loyiha qanchaga tushdi: vaqti yozilgan sessiyalar bo'yicha 3.8 soat (qolgan sessiyalarniki noma'lum),
  token va narx noma'lum (`ai-log/COSTS.md`)
- Promptlar soni: 192, o'rtacha baho: 3.7 (birinchi kun) → 4.1 (oxirgi kun) (`ai-log/PROGRESS.md`)
- Eng yaxshi promptim va nega:

  > menga docs/FRONTEND_BRIEF.md faylidagi yo'riqnoma bo'yicha dubay mall savdo markaziga o'xshagan sayt dizaynini figma orqali 3 xil variantda tayyorlab ko'rsat ,
  > qaysi biri maqul kelsa shuni tanlaymiz . kod yozma faqat dizaynni korsat barcha endpointlar uchun va 3 xil variantda

  Natijada ortiqcha narsalar so'ralmadi, ortiqcha kod yozish yoki mavjudlarini o'zgartirishga hojat
  qolmadi va ish tez bitdi.

- AI xato qilgan joy va men uni qanday topdim: repository organization'ga tegishli, uni Netlify'ga
  deploy qilish uchun ruxsat kerak edi. AI buni inobatga olmasdan deploy bosqichlarini tushuntirdi.
  Ruxsat olishga vaqt kam bo'lgani uchun loyiha Netlify'ga boshqa yo'l bilan deploy qilindi va hozir
  yaxshi ishlayapti.

## 7. Qiyinchiliklar
Xarita bilan ishlash uchun qaysi yo'ldan yurishni tanlash qiyin bo'ldi. Bir nechta AI vositasidan
so'radim va har biri har xil taklif berdi. Yechim: barcha javoblarni bitta AI'ga xulosa qilish uchun
yubordim va u bergan variantlar asosida loyihani tuzdim.

## 8. Keyingi qadam
Keyingi loyihalarda AI bilan integratsiya qilishni rejalashtirganman: ayrim vazifalarni AI bajaradi,
AI chat bot qo'shiladi.
