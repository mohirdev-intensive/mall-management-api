#!/usr/bin/env python3
"""Calls every API endpoint on a LOCAL server and writes the docs from the real answers.

    docker compose up -d && docker compose exec web python manage.py seed_demo
    python3 scripts/api_docs.py

Writes docs/API.md (Uzbek) and docs/postman_collection.json. Creates one test buyer each run.
Reads the e-mail links from `docker compose logs web` (the console e-mail backend).
"""

import json
import quopri
import random
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from http.cookiejar import CookieJar
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = 'http://127.0.0.1:8000/api/v1'
ZERO_ID = '00000000-0000-4000-8000-000000000000'

jar = CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
results = []  # (endpoint key, case, expected, got)
examples = {}  # endpoint key -> (request body, status, answer)
state = {}


def call(method, path, body=None, token=None, headers=None):
    request = urllib.request.Request(BASE + path, method=method, data=None if body is None else json.dumps(body).encode())
    request.add_header('Content-Type', 'application/json')
    if token:
        request.add_header('Authorization', f'Bearer {token}')
    for name, value in (headers or {}).items():
        request.add_header(name, value)
    while True:
        try:
            with opener.open(request, timeout=20) as response:
                status, raw = response.status, response.read()
        except urllib.error.HTTPError as error:
            status, raw = error.code, error.read()
            if status == 429:  # auth endpoints allow 10 per minute
                wait = int(error.headers.get('Retry-After', '60')) + 1
                print(f'  rate limit, waiting {wait}s', flush=True)
                time.sleep(wait)
                continue
        try:
            return status, json.loads(raw)
        except ValueError:
            return status, raw.decode(errors='replace')[:200]


def check(key, case, expected, method, path, body=None, example=False, **kw):
    status, answer = call(method, path, body, **kw)
    results.append((key, case, expected, status))
    if example:
        examples[key] = (body, status, answer)
    if status != expected:
        print(f'  FAIL {key} [{case}] expected {expected}, got {status}: {str(answer)[:200]}')
    return answer


def email_link(address, kind):
    """uid and token from the newest e-mail of this kind, printed by the console backend."""
    for _ in range(10):
        log = subprocess.run(['docker', 'compose', 'logs', '--no-log-prefix', '--since', '10m', 'web'],
                             cwd=ROOT, capture_output=True, text=True, check=True).stdout
        for block in reversed(log.split('Content-Type: text/plain')):
            text = quopri.decodestring(block.encode()).decode(errors='replace')
            match = re.search(rf'/{kind}\?uid=([\w-]+)&token=([\w-]+)', text)
            if match and address in block:
                return match.group(1), match.group(2)
        time.sleep(2)
    sys.exit(f'No {kind} e-mail found in the web log.')


def email_code(address):
    """The newest 6-digit code e-mailed to this address."""
    for _ in range(10):
        log = subprocess.run(['docker', 'compose', 'logs', '--no-log-prefix', '--since', '5m', 'web'],
                             cwd=ROOT, capture_output=True, text=True, check=True).stdout
        for block in reversed(log.split('Content-Type: text/plain')):
            match = re.search(r'kodi: (\d{6})', quopri.decodestring(block.encode()).decode(errors='replace'))
            if match and address in block:
                return match.group(1)
        time.sleep(2)
    sys.exit('No code e-mail found in the web log.')


def run():
    number = f'{random.randrange(10**6):06d}'
    phone = f'+998000{number}'  # 00 is not a real operator code
    email = f'api-test-{number}@example.com'
    password = f'Sinov-{number}-parol'

    check('health', 'server va baza ishlayapti', 200, 'GET', '/health/', example=True)
    check('mall', 'markaz ma’lumoti', 200, 'GET', '/mall/', example=True)
    check('categories', 'ro‘yxat', 200, 'GET', '/categories/', example=True)
    check('floors', 'ro‘yxat', 200, 'GET', '/floors/', example=True)
    check('shops', 'ro‘yxat', 200, 'GET', '/shops/?lang=uz-lat', example=True)
    found = check('shops', 'qidiruv: mahsulot nomi bo‘yicha', 200, 'GET', '/shops/?q=Smartfon')
    results.append(('shops', 'qidiruv Demo Texno ni topdi', True, any(s.get('slug') == 'demo-texno' for s in found['results'])))
    check('shops', 'kategoriya va qavat filtri', 200, 'GET', '/shops/?category=demo-services&floor=1')
    check('shops', 'tanlangan do‘konlar', 200, 'GET', '/shops/?featured=true&page_size=100')
    check('shops', 'qavat son emas', 400, 'GET', '/shops/?floor=abc')
    check('shops', 'mavjud bo‘lmagan sahifa', 404, 'GET', '/shops/?page=999')
    shop = check('shop', 'bitta do‘kon', 200, 'GET', '/shops/demo-moda/?lang=ru', example=True)
    check('shop', 'do‘kon yo‘q', 404, 'GET', '/shops/bunday-dokon-yoq/')
    check('news', 'markaz yangiliklari', 200, 'GET', '/news/', example=True)
    check('promotions', 'faol aksiyalar', 200, 'GET', '/promotions/', example=True)
    check('instagram', 'markaz postlari', 200, 'GET', '/instagram/', example=True)

    check('register', 'telefon noto‘g‘ri', 400, 'POST', '/auth/register/', {'phone': '12', 'password': password})
    check('register', 'parol juda qisqa', 400, 'POST', '/auth/register/', {'phone': phone, 'password': '123'})
    answer = check('register', 'yangi xaridor', 201, 'POST', '/auth/register/',
                   {'phone': phone, 'password': password, 'email': email}, example=True)
    token = answer['access']
    check('register', 'telefon band', 400, 'POST', '/auth/register/', {'phone': phone, 'password': password})
    check('login', 'parol xato', 400, 'POST', '/auth/login/', {'phone': phone, 'password': 'xato-parol-123'})
    token = check('login', 'to‘g‘ri parol', 200, 'POST', '/auth/login/', {'phone': phone, 'password': password}, example=True)['access']
    check('me', 'tokensiz', 401, 'GET', '/auth/me/')
    check('me', 'soxta token', 401, 'GET', '/auth/me/', token='soxta.token.qiymati')
    check('me', 'o‘z profili', 200, 'GET', '/auth/me/', token=token, example=True)
    check('cart', 'tasdiqlanmagan xaridor', 403, 'GET', '/cart/', token=token)

    check('refresh', 'maxsus sarlavhasiz', 403, 'POST', '/auth/refresh/')
    token = check('refresh', 'cookie bilan', 200, 'POST', '/auth/refresh/', headers={'X-Requested-With': 'fetch'}, example=True)['access']

    check('tg_link', 'tokensiz', 401, 'POST', '/auth/telegram/link/')
    check('tg_link', 'havola olish', 200, 'POST', '/auth/telegram/link/', token=token, example=True)

    check('email_request', 'xat yuborish', 200, 'POST', '/auth/email/verify/request/', token=token, example=True)
    check('email_confirm', 'xato token', 400, 'POST', '/auth/email/verify/confirm/', {'uid': 'xx', 'token': 'xx'})
    uid, key = email_link(email, 'verify-email')
    check('email_confirm', 'xatdagi havola', 200, 'POST', '/auth/email/verify/confirm/', {'uid': uid, 'token': key}, example=True)

    item = next(i for i in shop['items'] if i.get('is_available', True))['id']
    check('cart', 'bo‘sh savat', 200, 'GET', '/cart/', token=token)
    check('checkout_code', 'bo‘sh savat', 400, 'POST', '/cart/checkout/code/', token=token)
    check('tg_verify', 'xato kod', 400, 'POST', '/auth/telegram/verify/', {'code': '000000'}, token=token, example=True)
    check('cart_add', 'mahsulot qo‘shish', 201, 'POST', '/cart/items/', {'item': item, 'quantity': 2}, token=token, example=True)
    check('cart_add', 'miqdor 0', 400, 'POST', '/cart/items/', {'item': item, 'quantity': 0}, token=token)
    check('cart_add', 'ombordagidan ko‘p', 400, 'POST', '/cart/items/', {'item': item, 'quantity': 999}, token=token)
    check('cart_add', 'mahsulot yo‘q', 404, 'POST', '/cart/items/', {'item': ZERO_ID, 'quantity': 1}, token=token)
    check('cart', 'savatni ko‘rish', 200, 'GET', '/cart/?lang=uz-lat', token=token, example=True)
    check('cart_item_patch', 'miqdorni o‘zgartirish', 200, 'PATCH', f'/cart/items/{item}/', {'quantity': 3}, token=token, example=True)
    check('cart_item_patch', 'son emas', 400, 'PATCH', f'/cart/items/{item}/', {'quantity': 'uch'}, token=token)
    check('cart_item_delete', 'o‘chirish', 200, 'DELETE', f'/cart/items/{item}/', token=token, example=True)
    check('cart_item_delete', 'savatda yo‘q', 404, 'DELETE', f'/cart/items/{item}/', token=token)
    call('POST', '/cart/items/', {'item': item, 'quantity': 1}, token=token)
    check('checkout', 'kodsiz', 400, 'POST', '/cart/checkout/', token=token)
    check('checkout_code', 'kod yuborish', 200, 'POST', '/cart/checkout/code/', token=token, example=True)
    order = check('checkout', 'buyurtma berish', 201, 'POST', '/cart/checkout/', {'code': email_code(email)},
                  token=token, example=True)[0]['id']
    check('orders', 'o‘z buyurtmalari', 200, 'GET', '/orders/?lang=ru', token=token, example=True)
    check('order', 'bitta buyurtma', 200, 'GET', f'/orders/{order}/', token=token, example=True)
    check('order', 'mavjud emas', 404, 'GET', f'/orders/{ZERO_ID}/', token=token)

    check('me_patch', 'ismni o‘zgartirish', 200, 'PATCH', '/auth/me/', {'name': 'Sinov'}, token=token, example=True)
    check('item', 'bitta mahsulot', 200, 'GET', f'/items/{item}/?lang=ru', example=True)
    check('item', 'mahsulot yo‘q', 404, 'GET', f'/items/{ZERO_ID}/')
    check('mall_comment_add', 'tokensiz', 401, 'POST', '/mall/comments/', {'text': 'Sinov'})
    mine = [check('mall_comment_add', 'markazga fikr', 201, 'POST', '/mall/comments/', {'text': 'Toza va qulay', 'rating': 5},
                  token=token, example=True)['id']]
    check('shop_comment_add', 'yakunlanmagan buyurtma bilan yulduz', 400, 'POST', '/shops/demo-moda/comments/',
          {'text': 'Sinov', 'rating': 5}, token=token)
    mine.append(check('shop_comment_add', 'do‘konga fikr', 201, 'POST', '/shops/demo-moda/comments/',
                      {'text': 'Tanlov katta'}, token=token, example=True)['id'])
    mine.append(check('item_comment_add', 'mahsulotga fikr', 201, 'POST', f'/items/{item}/comments/',
                      {'text': 'Sifati yaxshi'}, token=token, example=True)['id'])
    check('mall_comments', 'ro‘yxat', 200, 'GET', '/mall/comments/', example=True)
    check('shop_comments', 'ro‘yxat', 200, 'GET', '/shops/demo-moda/comments/', example=True)
    check('item_comments', 'ro‘yxat', 200, 'GET', f'/items/{item}/comments/', example=True)
    check('comment_patch', 'o‘z fikrini o‘zgartirish', 200, 'PATCH', f'/comments/{mine[0]}/', {'text': 'Juda qulay'},
          token=token, example=True)
    for number_, comment in enumerate(mine):  # also cleans up the test commentaries
        check('comment_delete', 'o‘chirish', 204, 'DELETE', f'/comments/{comment}/', token=token, example=number_ == 0)
    check('comment_delete', 'mavjud emas', 404, 'DELETE', f'/comments/{ZERO_ID}/', token=token)

    # A second verified-looking account must not see the first buyer's order.
    other = f'+998001{number}'
    stranger = call('POST', '/auth/register/', {'phone': other, 'password': password, 'email': f'b-{email}'})[1]['access']
    call('POST', '/auth/email/verify/request/', token=stranger)
    uid, key = email_link(f'b-{email}', 'verify-email')
    call('POST', '/auth/email/verify/confirm/', {'uid': uid, 'token': key})
    check('order', 'birovning buyurtmasi', 404, 'GET', f'/orders/{order}/', token=stranger)

    check('reset', 'email mavjud emas (javob bir xil)', 200, 'POST', '/auth/password/reset/', {'email': 'yoq@example.com'})
    check('reset', 'tasdiqlangan email', 200, 'POST', '/auth/password/reset/', {'email': email}, example=True)
    check('reset_confirm', 'xato token', 400, 'POST', '/auth/password/reset/confirm/', {'uid': 'xx', 'token': 'xx', 'password': password})
    uid, key = email_link(email, 'reset-password')
    check('reset_confirm', 'yangi parol', 200, 'POST', '/auth/password/reset/confirm/',
          {'uid': uid, 'token': key, 'password': password + '-yangi'}, example=True)
    call('POST', '/auth/login/', {'phone': phone, 'password': password + '-yangi'})
    check('tg_reset', 'Telegram bog‘lanmagan telefon (javob bir xil)', 200, 'POST', '/auth/password/reset/telegram/', {'phone': phone}, example=True)
    check('tg_reset_confirm', 'xato kod', 400, 'POST', '/auth/password/reset/telegram/confirm/',
          {'phone': phone, 'code': '000000', 'password': password}, example=True)
    check('logout', 'chiqish', 200, 'POST', '/auth/logout/', example=True)
    check('refresh', 'chiqqandan keyin', 401, 'POST', '/auth/refresh/', headers={'X-Requested-With': 'fetch'})


# (key, group, method, path, who may call, title, description, parameters)
BUYER = 'Tasdiqlangan xaridor (Bearer token)'
ANY = 'Hamma'
USER = 'Kirgan foydalanuvchi (Bearer token)'
LANG = '`lang` = `uz-lat` (standart), `uz-cyr`, `ru`, `en`'
ENDPOINTS = [
    ('health', 'Tizim', 'GET', '/health/', ANY, 'Holat tekshiruvi', 'Server va baza ishlayotganini bildiradi. Baza javob bermasa 503.', ''),
    ('mall', 'Katalog', 'GET', '/mall/', ANY, 'Savdo markazi', 'Markazning nomi, manzili va ish vaqti.', LANG),
    ('categories', 'Katalog', 'GET', '/categories/', ANY, 'Kategoriyalar', 'Do‘konlarni filtrlash uchun kategoriyalar.', LANG),
    ('floors', 'Katalog', 'GET', '/floors/', ANY, 'Qavatlar', 'Faqat nashr qilingan qavatlar. `spaces` — bo‘sh do‘kon joylari: status `for_rent`, `opening_soon` yoki `repair`.', LANG),
    ('shops', 'Katalog', 'GET', '/shops/', ANY, 'Do‘konlar va qidiruv', 'Sahifada 20 tadan.', '`q` qidiruv matni (do‘kon va mahsulot nomi); `lang_only=true` faqat tanlangan tilda qidirish; `category` slug; `floor` qavat raqami; `featured=true` tanlangan do‘konlar; `page`; `page_size` (sukut 20, ko‘pi bilan 100); ' + LANG),
    ('shop', 'Katalog', 'GET', '/shops/{slug}/', ANY, 'Do‘kon sahifasi', 'Do‘kon, uning mahsulotlari va postlari.', LANG),
    ('item', 'Katalog', 'GET', '/items/{id}/', ANY, 'Bitta mahsulot', 'Narxi, do‘koni, videolari va reytingi.', LANG),
    ('news', 'Katalog', 'GET', '/news/', ANY, 'Savdo markazi yangiliklari', 'Yangisi birinchi, 20 tadan.', '`page`; ' + LANG),
    ('promotions', 'Katalog', 'GET', '/promotions/', ANY, 'Aksiyalar', 'Faqat hozir amal qilayotgan aksiyalar, yangisi birinchi.', LANG),
    ('instagram', 'Katalog', 'GET', '/instagram/', ANY, 'Instagram postlari', 'Markazning o‘z postlari; `scope=all` da do‘konlarniki ham (ko‘pi bilan 12 ta). Har birida `title`, `cover`, `shop`.', '`scope=all`; `kind=video`; ' + LANG),
    ('mall_comments', 'Fikrlar', 'GET', '/mall/comments/', ANY, 'Markaz haqidagi fikrlar', 'Yangisi birinchi, 20 tadan.', '`page`; ' + LANG),
    ('mall_comment_add', 'Fikrlar', 'POST', '/mall/comments/', BUYER, 'Markaz haqida fikr yozish', '`text` (1000 belgigacha), `rating` 1–5 ixtiyoriy (bir marta). 5 so‘rov/daqiqa.', LANG),
    ('shop_comments', 'Fikrlar', 'GET', '/shops/{slug}/comments/', ANY, 'Do‘kon haqidagi fikrlar', 'Yangisi birinchi, 20 tadan.', '`page`; ' + LANG),
    ('shop_comment_add', 'Fikrlar', 'POST', '/shops/{slug}/comments/', BUYER, 'Do‘kon haqida fikr yozish', '`text`; `rating` faqat buyurtmasi yakunlangan xaridorga, bir marta.', LANG),
    ('item_comments', 'Fikrlar', 'GET', '/items/{id}/comments/', ANY, 'Mahsulot haqidagi fikrlar', 'Yangisi birinchi, 20 tadan.', '`page`; ' + LANG),
    ('item_comment_add', 'Fikrlar', 'POST', '/items/{id}/comments/', BUYER, 'Mahsulot haqida fikr yozish', '`text`; `rating` faqat shu mahsulotni olgan xaridorga, bir marta.', LANG),
    ('comment_patch', 'Fikrlar', 'PATCH', '/comments/{id}/', BUYER, 'O‘z fikrini o‘zgartirish', 'Matn o‘zgarsa do‘kon javobi o‘chadi. Yashirilgan fikr o‘zgartirilmaydi.', LANG),
    ('comment_delete', 'Fikrlar', 'DELETE', '/comments/{id}/', BUYER, 'O‘z fikrini o‘chirish', 'Javob tanasi yo‘q (204).', ''),
    ('me_patch', 'Hisob', 'PATCH', '/auth/me/', USER, 'Ismni o‘zgartirish', '`name` (50 belgigacha): fikr yonida ko‘rinadi.', ''),
    ('register', 'Hisob', 'POST', '/auth/register/', ANY, 'Ro‘yxatdan o‘tish', 'Xaridor hisobi yaratadi. `phone` va `password` (kamida 8 belgi) majburiy, `email` ixtiyoriy. Refresh token `httpOnly` cookie’da keladi. 10 so‘rov/daqiqa.', ''),
    ('login', 'Hisob', 'POST', '/auth/login/', ANY, 'Kirish', 'Xato bo‘lsa sabab ochiq aytilmaydi. 10 so‘rov/daqiqa.', ''),
    ('refresh', 'Hisob', 'POST', '/auth/refresh/', 'Refresh cookie', 'Tokenni yangilash', '`X-Requested-With` sarlavhasi majburiy. Refresh token har safar almashadi.', ''),
    ('logout', 'Hisob', 'POST', '/auth/logout/', 'Refresh cookie', 'Chiqish', 'Refresh token bekor qilinadi.', ''),
    ('me', 'Hisob', 'GET', '/auth/me/', USER, 'Mening profilim', 'Kim kirgani va nima tasdiqlangani.', ''),
    ('tg_link', 'Tasdiqlash', 'POST', '/auth/telegram/link/', USER, 'Telegram havolasi', 'Bir martalik bot havolasi, 15 daqiqa amal qiladi.', ''),
    ('tg_verify', 'Tasdiqlash', 'POST', '/auth/telegram/verify/', USER, 'Telefonni kod bilan tasdiqlash', 'Botga kontakt yuborilgach bot bergan 6 xonali `code`. 5 daqiqa, 5 urinish.', ''),
    ('tg_reset', 'Tasdiqlash', 'POST', '/auth/password/reset/telegram/', ANY, 'Parolni Telegram orqali tiklash', '`phone`. Javob har doim bir xil.', ''),
    ('tg_reset_confirm', 'Tasdiqlash', 'POST', '/auth/password/reset/telegram/confirm/', ANY, 'Telegram kodi bilan yangi parol', '`phone`, `code`, `password`.', 'Kod botdan ham olinadi: `https://t.me/<bot>?start=reset`. Parol o‘zgarsa eski sessiyalar tugaydi. `email_unverified: true` bo‘lsa, email qayta tasdiqlanishi kerak.'),
    ('email_request', 'Tasdiqlash', 'POST', '/auth/email/verify/request/', USER, 'Email xatini yuborish', 'Hisobdagi emailga havola yuboradi.', ''),
    ('email_confirm', 'Tasdiqlash', 'POST', '/auth/email/verify/confirm/', ANY, 'Emailni tasdiqlash', 'Xatdagi `uid` va `token`.', ''),
    ('reset', 'Tasdiqlash', 'POST', '/auth/password/reset/', ANY, 'Parolni tiklash so‘rovi', 'Javob har doim bir xil (email bor-yo‘qligi oshkor bo‘lmaydi).', ''),
    ('reset_confirm', 'Tasdiqlash', 'POST', '/auth/password/reset/confirm/', ANY, 'Yangi parol o‘rnatish', '`uid`, `token`, `password`.', ''),
    ('cart', 'Savat', 'GET', '/cart/', BUYER, 'Savatni ko‘rish', 'Do‘konlar bo‘yicha guruhlangan.', LANG),
    ('cart_add', 'Savat', 'POST', '/cart/items/', BUYER, 'Savatga qo‘shish', '`item` (UUID), `quantity` 1–999. Mavjud qator miqdori almashtiriladi.', LANG),
    ('cart_item_patch', 'Savat', 'PATCH', '/cart/items/{item_id}/', BUYER, 'Miqdorni o‘zgartirish', '`quantity`; 0 bo‘lsa qator o‘chadi.', LANG),
    ('cart_item_delete', 'Savat', 'DELETE', '/cart/items/{item_id}/', BUYER, 'Savatdan o‘chirish', '', LANG),
    ('checkout_code', 'Buyurtma', 'POST', '/cart/checkout/code/', BUYER, 'Buyurtma kodini yuborish', 'Telegram’ga, u bog‘lanmagan bo‘lsa emailga. Qayta so‘rash 60 soniyadan keyin.', ''),
    ('checkout', 'Buyurtma', 'POST', '/cart/checkout/', BUYER, 'Buyurtma berish', '`code` majburiy. Har bir do‘kon uchun alohida buyurtma. Bitta qator yaroqsiz bo‘lsa, hech biri yaratilmaydi. To‘lov yo‘q.', LANG),
    ('orders', 'Buyurtma', 'GET', '/orders/', BUYER, 'Buyurtmalarim', '', LANG),
    ('order', 'Buyurtma', 'GET', '/orders/{id}/', BUYER, 'Bitta buyurtma', 'Faqat o‘ziniki; birovniki 404.', LANG),
]

SECRET = re.compile(r'(access|token|uid|password|url|^code)$')


def shorten(value, key=''):
    """Short, safe example: one element per list, no tokens or passwords."""
    if isinstance(value, dict):
        return {k: shorten(v, k) for k, v in value.items()}
    if isinstance(value, list):
        return [shorten(value[0], key)] + (['…'] if len(value) > 1 else []) if value else []
    if isinstance(value, str):
        if SECRET.search(key):
            return '<maxfiy>'
        return value if len(value) < 80 else value[:77] + '…'
    return value


def write_docs():
    passed = sum(1 for _, _, expected, got in results if expected == got)
    lines = [
        '# Savdo markazi API hujjati', '',
        f'Bu fayl `scripts/api_docs.py` tomonidan yaratiladi: javob misollari ishlab turgan lokal serverdan olingan ({time.strftime("%Y-%m-%d")}). Qo‘lda tahrirlamang.', '',
        '## Umumiy', '',
        '- Asosiy manzil: `http://localhost:8000/api/v1` (server domeni hali o‘rnatilmagan).',
        '- Format: JSON. Narxlar butun so‘mda.',
        '- Kirish: `Authorization: Bearer <access>`. Access token xotirada saqlanadi, refresh token `httpOnly` cookie’da.',
        '- **Tasdiqlangan xaridor:** Telegram bot yoki email orqali tasdiqlangan hisob. Savat va buyurtma faqat ularga.',
        '- Cheklov: kirmagan so‘rovlar 300/daqiqa; kirish, ro‘yxat, tasdiqlash, parol so‘rovlari 10/daqiqa; fikr yozish 5/daqiqa (429).',
        '- Ro‘yxatlar: `count`, `next`, `previous`, `results` (20 tadan).', '',
        '## Xato kodlari', '', '| Kod | Ma’nosi |', '|---|---|',
        '| 400 | Ma’lumot noto‘g‘ri |', '| 401 | Token yo‘q yoki yaroqsiz |', '| 403 | Ruxsat yo‘q (tasdiqlanmagan yoki sarlavha yetishmaydi) |',
        '| 404 | Topilmadi |', '| 429 | So‘rovlar juda ko‘p |', '',
        '## Sinov natijasi', '', f'**{passed} / {len(results)}** holat kutilgandek.', '',
        '| Endpoint | Holat | Kutilgan | Olingan | Natija |', '|---|---|---|---|---|',
    ]
    paths = {e[0]: f'{e[2]} {e[3]}' for e in ENDPOINTS}
    lines += [f'| `{paths[k]}` | {case} | {exp} | {got} | {"✅" if exp == got else "❌"} |' for k, case, exp, got in results]
    group = None
    for key, name, method, path, who, title, about, params in ENDPOINTS:
        if name != group:
            group = name
            lines += ['', f'## {name}']
        lines += ['', f'### {title}', '', f'`{method} {path}` · Kim: {who}']
        if about:
            lines += ['', about]
        if params:
            lines += ['', f'Parametrlar: {params}']
        if key in examples:
            body, status, answer = examples[key]
            if body is not None:
                lines += ['', 'So‘rov:', '```json', json.dumps(shorten(body), ensure_ascii=False, indent=2), '```']
            lines += ['', f'Javob `{status}`:', '```json', json.dumps(shorten(answer), ensure_ascii=False, indent=2), '```']
    (ROOT / 'docs' / 'API.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')


def write_collection():
    """Postman v2.1. Login saves {{access}}; the shop page saves {{item_id}}; checkout saves {{order_id}}."""
    bodies = {
        'register': {'phone': '{{phone}}', 'password': '{{password}}', 'email': '{{email}}'},
        'login': {'phone': '{{phone}}', 'password': '{{password}}'},
        'email_confirm': {'uid': '{{uid}}', 'token': '{{email_token}}'},
        'reset': {'email': '{{email}}'},
        'reset_confirm': {'uid': '{{uid}}', 'token': '{{email_token}}', 'password': '{{password}}'},
        'cart_add': {'item': '{{item_id}}', 'quantity': 1},
        'cart_item_patch': {'quantity': 2},
        'tg_verify': {'code': '{{code}}'},
        'me_patch': {'name': 'Ali'},
        'mall_comment_add': {'text': 'Toza va qulay', 'rating': 5},
        'shop_comment_add': {'text': 'Tanlov katta'},
        'item_comment_add': {'text': 'Sifati yaxshi'},
        'comment_patch': {'text': 'Juda qulay'},
        'checkout': {'code': '{{code}}'},
        'tg_reset': {'phone': '{{phone}}'},
        'tg_reset_confirm': {'phone': '{{phone}}', 'code': '{{code}}', 'password': '{{password}}'},
    }
    save = {
        'login': "if (pm.response.code === 200) pm.collectionVariables.set('access', pm.response.json().access);",
        'register': "if (pm.response.code === 201) pm.collectionVariables.set('access', pm.response.json().access);",
        'refresh': "if (pm.response.code === 200) pm.collectionVariables.set('access', pm.response.json().access);",
        'shop': "if (pm.response.code === 200) pm.collectionVariables.set('item_id', pm.response.json().items[0].id);",
        'checkout': "if (pm.response.code === 201) pm.collectionVariables.set('order_id', pm.response.json()[0].id);",
        **{key: "if (pm.response.code === 201) pm.collectionVariables.set('comment_id', pm.response.json().id);"
           for key in ('mall_comment_add', 'shop_comment_add', 'item_comment_add')},
    }
    groups = {}
    for key, group, method, path, who, title, about, _ in ENDPOINTS:
        ident = '{{item_id}}' if path.startswith('/items/') else '{{comment_id}}' if path.startswith('/comments/') else '{{order_id}}'
        url = '{{base_url}}' + path.replace('{slug}', 'demo-moda').replace('{item_id}', '{{item_id}}').replace('{id}', ident)
        request = {'method': method, 'url': url, 'description': about, 'header': []}
        if who in (USER, BUYER):
            request['auth'] = {'type': 'bearer', 'bearer': [{'key': 'token', 'value': '{{access}}', 'type': 'string'}]}
        else:
            request['auth'] = {'type': 'noauth'}
        if key == 'refresh':
            request['header'].append({'key': 'X-Requested-With', 'value': 'postman'})
        if key in bodies:
            request['body'] = {'mode': 'raw', 'raw': json.dumps(bodies[key], indent=2), 'options': {'raw': {'language': 'json'}}}
        entry = {'name': title, 'request': request}
        if key in save:
            entry['event'] = [{'listen': 'test', 'script': {'type': 'text/javascript', 'exec': [save[key]]}}]
        groups.setdefault(group, []).append(entry)
    variables = {'base_url': 'http://localhost:8000/api/v1', 'phone': '+998000000001', 'password': '', 'email': 'sinov@example.com',
                 'access': '', 'comment_id': '', 'item_id': '', 'order_id': '', 'uid': '', 'email_token': '', 'code': ''}
    collection = {
        'info': {'name': 'Savdo markazi API', 'schema': 'https://schema.getpostman.com/json/collection/v2.1.0/collection.json'},
        'variable': [{'key': k, 'value': v} for k, v in variables.items()],
        'item': [{'name': name, 'item': entries} for name, entries in groups.items()],
    }
    (ROOT / 'docs' / 'postman_collection.json').write_text(json.dumps(collection, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    run()
    write_docs()
    write_collection()
    failed = [r for r in results if r[2] != r[3]]
    print(f'{len(results) - len(failed)}/{len(results)} passed, {len(ENDPOINTS)} endpoints')
    sys.exit(1 if failed else 0)
