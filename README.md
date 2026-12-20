<h1 align="center">Savdo markazi portali</h1>

<p align="center">
  Onlayn portal: xaridor savdo markazidagi do'konni topadi, ijarachi o'z do'konini o'zi yuritadi.<br>
  <sub>Versiya 0.0.0 (rejalashtirish) · Django · aiogram · PostgreSQL</sub>
</p>

<p align="center"><b>Holat:</b> rejalashtirish bosqichi. Kod hali yozilmagan. Jonli havola 1.0.0 dan keyin.</p>

---

# 1-qism: mahsulot

## Muammo

Savdo markazida yuzlab do'kon bor, lekin xaridor kerakli do'konni topish uchun qavatlarda aylanadi. Ijarachi o'z do'koni haqida onlayn ma'lumotni yangilay olmaydi, markaz esa ma'lumotni qo'lda tarqatadi.

## Nima qiladi (rejalashtirilgan)

- **Do'konni topish:** nom, kategoriya (kiyim, poyabzal, kosmetika...) yoki qavat bo'yicha qidiruv. Lotin, kirill va rus tillarida.
- **Qavat xaritasi:** do'konni tanlasangiz, u qaysi qavatda ekanini xaritada ko'rasiz (telefonda ham).
- **Ijarachi kabineti:** ijarachi o'z mahsulot, xizmat va akciyasini kiritadi.
- **Telegram bot:** qidiruv, akciyalar va aloqa telefonda.

Analitika va to'lov keyingi bosqichda.

---

# 2-qism: muhandislar uchun

## Holat

Hozir: rejalashtirish. Hujjatlar:
- `docs/PRD.md`: nima va nega
- `docs/RESEARCH.md`: manbalar va tanlovlar
- `docs/ARCHITECTURE.md`: arxitektura
- `docs/STAGES.md`: 0.1.0 dan 1.0.0 gacha bosqichlar
- `docs/decisions.md`: qarorlar tarixi
- `docs/OPEN_QUESTIONS.md`: javob kutilayotgan savollar

## Stack

Python 3, Django, aiogram (Telegram bot), PostgreSQL. Qaror: `docs/decisions.md` (2026-12-20).

## Ishga tushirish

Hali yo'q. 0.1.0 bosqichida (Stage 1) qo'shiladi. Bu bo'lim o'sha paytda yangilanadi.

## Talab qilingan sirlar

Kodda parol yoki API kalit bo'lmaydi. Sozlamalar `.env` da (`.env.example` ga qarang, u 0.1.0 da qo'shiladi).
