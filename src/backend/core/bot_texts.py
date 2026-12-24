"""Every text the bot sends, in the 4 site languages.

The order in each tuple is LANGUAGES. A new text must have all four (a test checks it).
"""

from .serializers import DEFAULT_LANGUAGE

LANGUAGES = ('uz-lat', 'uz-cyr', 'ru', 'en')
LANGUAGE_NAMES = {'uz-lat': 'O‘zbekcha', 'uz-cyr': 'Ўзбекча', 'ru': 'Русский', 'en': 'English'}

TEXTS = {
    # account linking
    'no_code': (
        'Savat va buyurtma uchun saytda ro‘yxatdan o‘ting va «Telegram bilan bog‘lash» tugmasini bosing.',
        'Сават ва буюртма учун сайтда рўйхатдан ўтинг ва «Telegram билан боғлаш» тугмасини босинг.',
        'Чтобы пользоваться корзиной и заказывать, зарегистрируйтесь на сайте и нажмите «Привязать Telegram».',
        'To use the cart and order, sign up on the website and press “Link Telegram”.',
    ),
    'code_ok': (
        'Tasdiqlash uchun pastdagi tugma orqali telefon raqamingizni yuboring.',
        'Тасдиқлаш учун пастдаги тугма орқали телефон рақамингизни юборинг.',
        'Для подтверждения отправьте свой номер телефона кнопкой ниже.',
        'To confirm, send your phone number with the button below.',
    ),
    'code_bad': (
        'Havola yaroqsiz yoki muddati o‘tgan. Saytdan qaytadan oling.',
        'Ҳавола яроқсиз ёки муддати ўтган. Сайтдан қайтадан олинг.',
        'Ссылка недействительна или устарела. Получите новую на сайте.',
        'The link is invalid or expired. Get a new one on the website.',
    ),
    'code_sent': (
        'Tasdiqlash kodingiz: {code}\nUni saytga kiriting. 5 daqiqa amal qiladi.\nKodni hech kimga bermang.',
        'Тасдиқлаш кодингиз: {code}\nУни сайтга киритинг. 5 дақиқа амал қилади.\nКодни ҳеч кимга берманг.',
        'Ваш код подтверждения: {code}\nВведите его на сайте. Действует 5 минут.\nНикому не сообщайте код.',
        'Your confirmation code: {code}\nEnter it on the website. It works for 5 minutes.\nDo not share it.',
    ),
    'contact_not_yours': (
        'Iltimos, faqat o‘zingizning kontaktingizni yuboring.',
        'Илтимос, фақат ўзингизнинг контактингизни юборинг.',
        'Пожалуйста, отправьте только свой контакт.',
        'Please send your own contact only.',
    ),
    'no_pending_link': (
        'Avval saytdan havola oling.',
        'Аввал сайтдан ҳавола олинг.',
        'Сначала получите ссылку на сайте.',
        'Get a link on the website first.',
    ),
    'phone_mismatch': (
        'Bu raqam saytdagi hisobingiz raqamiga mos kelmadi.',
        'Бу рақам сайтдаги ҳисобингиз рақамига мос келмади.',
        'Этот номер не совпадает с номером вашего аккаунта на сайте.',
        'This number does not match the number of your website account.',
    ),
    'telegram_already_used': (
        'Bu Telegram akkaunt boshqa hisobga bog‘langan.',
        'Бу Telegram аккаунт бошқа ҳисобга боғланган.',
        'Этот Telegram уже привязан к другому аккаунту.',
        'This Telegram account is linked to another account.',
    ),
    'send_phone': ('📱 Telefonni yuborish', '📱 Телефонни юбориш', '📱 Отправить номер', '📱 Send my phone'),
    # codes sent from the website
    'code_checkout': ('Buyurtmani tasdiqlash kodi', 'Буюртмани тасдиқлаш коди', 'Код подтверждения заказа', 'Order confirmation code'),
    'code_password_reset': ('Parolni tiklash kodi', 'Паролни тиклаш коди', 'Код для сброса пароля', 'Password reset code'),
    'code_message': (
        '{what}: {code}\n5 daqiqa amal qiladi. Kodni hech kimga bermang.',
        '{what}: {code}\n5 дақиқа амал қилади. Кодни ҳеч кимга берманг.',
        '{what}: {code}\nДействует 5 минут. Никому не сообщайте код.',
        '{what}: {code}\nIt works for 5 minutes. Do not share it.',
    ),
    # menu
    'menu_catalog': ('🛍 Katalog', '🛍 Каталог', '🛍 Каталог', '🛍 Catalog'),
    'menu_search': ('🔍 Qidiruv', '🔍 Қидирув', '🔍 Поиск', '🔍 Search'),
    'menu_cart': ('🛒 Savat', '🛒 Сават', '🛒 Корзина', '🛒 Cart'),
    'menu_orders': ('📦 Buyurtmalarim', '📦 Буюртмаларим', '📦 Мои заказы', '📦 My orders'),
    'menu_language': ('🌐 Til', '🌐 Тил', '🌐 Язык', '🌐 Language'),
    'welcome': (
        'Assalomu alaykum! Pastdagi menyudan bo‘limni tanlang.',
        'Ассалому алайкум! Пастдаги менюдан бўлимни танланг.',
        'Здравствуйте! Выберите раздел в меню ниже.',
        'Hello! Choose a section in the menu below.',
    ),
    'choose_language': ('Tilni tanlang:', 'Тилни танланг:', 'Выберите язык:', 'Choose a language:'),
    'language_saved': ('Til saqlandi.', 'Тил сақланди.', 'Язык сохранён.', 'Language saved.'),
    'too_fast': (
        'Juda tez. Bir oz kuting.',
        'Жуда тез. Бир оз кутинг.',
        'Слишком часто. Подождите немного.',
        'Too fast. Wait a moment.',
    ),
    # catalog
    'catalog_title': ('Katalog. Bo‘limni tanlang:', 'Каталог. Бўлимни танланг:', 'Каталог. Выберите раздел:', 'Catalog. Choose a section:'),
    'by_floor': ('🏢 Qavatlar bo‘yicha', '🏢 Қаватлар бўйича', '🏢 По этажам', '🏢 By floor'),
    'by_category': ('🗂 Kategoriyalar', '🗂 Категориялар', '🗂 Категории', '🗂 Categories'),
    'choose_floor': ('Qavatni tanlang:', 'Қаватни танланг:', 'Выберите этаж:', 'Choose a floor:'),
    'shops_in': ('{name}: do‘konlar', '{name}: дўконлар', '{name}: магазины', '{name}: shops'),
    'no_shops': ('Hozircha do‘kon yo‘q.', 'Ҳозирча дўкон йўқ.', 'Пока нет магазинов.', 'No shops yet.'),
    'search_prompt': (
        'Do‘kon yoki mahsulot nomini yozing.',
        'Дўкон ёки маҳсулот номини ёзинг.',
        'Напишите название магазина или товара.',
        'Type the name of a shop or a product.',
    ),
    'search_results': ('“{query}” bo‘yicha natija:', '“{query}” бўйича натижа:', 'Результаты по запросу “{query}”:', 'Results for “{query}”:'),
    'search_nothing': (
        '“{query}” bo‘yicha hech narsa topilmadi.',
        '“{query}” бўйича ҳеч нарса топилмади.',
        'По запросу “{query}” ничего не найдено.',
        'Nothing found for “{query}”.',
    ),
    'search_narrow': (
        'Natija ko‘p. Aniqroq yozing.',
        'Натижа кўп. Аниқроқ ёзинг.',
        'Слишком много результатов. Уточните запрос.',
        'Too many results. Be more exact.',
    ),
    'not_found': ('Topilmadi. U o‘chirilgan bo‘lishi mumkin.', 'Топилмади. У ўчирилган бўлиши мумкин.', 'Не найдено. Возможно, удалено.', 'Not found. It may have been removed.'),
    'category': ('Kategoriya', 'Категория', 'Категория', 'Category'),
    'floor': ('Qavat', 'Қават', 'Этаж', 'Floor'),
    'phone': ('Telefon', 'Телефон', 'Телефон', 'Phone'),
    'hours': ('Ish vaqti', 'Иш вақти', 'Часы работы', 'Opening hours'),
    'products': ('Mahsulot va xizmatlar', 'Маҳсулот ва хизматлар', 'Товары и услуги', 'Products and services'),
    'no_items': ('Hozircha mahsulot yo‘q.', 'Ҳозирча маҳсулот йўқ.', 'Пока нет товаров.', 'No products yet.'),
    'price': ('Narx', 'Нарх', 'Цена', 'Price'),
    'price_fixed': ('{price} so‘m', '{price} сўм', '{price} сум', '{price} UZS'),
    'price_from': ('{price} so‘mdan', '{price} сўмдан', 'от {price} сум', 'from {price} UZS'),
    'price_ask': ('narxi so‘raladi', 'нархи сўралади', 'цена по запросу', 'price on request'),
    'unavailable': ('Hozir mavjud emas.', 'Ҳозир мавжуд эмас.', 'Сейчас нет в наличии.', 'Not available now.'),
    'ready_count': ('Sotuvda: {count} ta', 'Сотувда: {count} та', 'Доступно: {count} шт.', 'Ready to sell: {count}'),
    'back': ('⬅️ Orqaga', '⬅️ Орқага', '⬅️ Назад', '⬅️ Back'),
    'open_site': ('🌐 Saytda ochish', '🌐 Сайтда очиш', '🌐 Открыть на сайте', '🌐 Open on the website'),
    # cart
    'add_to_cart': ('➕ Savatga', '➕ Саватга', '➕ В корзину', '➕ Add to cart'),
    'added': ('Savatga qo‘shildi.', 'Саватга қўшилди.', 'Добавлено в корзину.', 'Added to the cart.'),
    'need_link': (
        'Bu bo‘lim uchun hisobingizni botga bog‘lang: saytga kiring va «Telegram bilan bog‘lash» tugmasini bosing.',
        'Бу бўлим учун ҳисобингизни ботга боғланг: сайтга киринг ва «Telegram билан боғлаш» тугмасини босинг.',
        'Для этого раздела привяжите аккаунт: войдите на сайт и нажмите «Привязать Telegram».',
        'Link your account first: log in on the website and press “Link Telegram”.',
    ),
    'cart_title': ('Savatingiz:', 'Саватингиз:', 'Ваша корзина:', 'Your cart:'),
    'cart_empty': ('Savat bo‘sh.', 'Сават бўш.', 'Корзина пуста.', 'The cart is empty.'),
    'total': ('Jami', 'Жами', 'Итого', 'Total'),
    'unpriced_note': (
        'Narxi so‘raladigan mahsulotlar jamiga kirmaydi.',
        'Нархи сўраладиган маҳсулотлар жамига кирмайди.',
        'Товары с ценой по запросу не входят в итог.',
        'Items with price on request are not in the total.',
    ),
    'checkout': ('✅ Buyurtma berish', '✅ Буюртма бериш', '✅ Оформить заказ', '✅ Place order'),
    'confirm_checkout': (
        'Buyurtmani tasdiqlaysizmi? To‘lov do‘konda.',
        'Буюртмани тасдиқлайсизми? Тўлов дўконда.',
        'Подтвердить заказ? Оплата в магазине.',
        'Confirm the order? You pay in the shop.',
    ),
    'yes_order': ('✅ Ha, tasdiqlayman', '✅ Ҳа, тасдиқлайман', '✅ Да, подтверждаю', '✅ Yes, confirm'),
    'cart_changed': (
        'Savat o‘zgargan. Qaytadan tekshiring.',
        'Сават ўзгарган. Қайтадан текширинг.',
        'Корзина изменилась. Проверьте ещё раз.',
        'The cart has changed. Check it again.',
    ),
    'problem_shop_closed': (
        '{name}: do‘kon buyurtma qabul qilmayapti.',
        '{name}: дўкон буюртма қабул қилмаяпти.',
        '{name}: магазин не принимает заказы.',
        '{name}: the shop is not taking orders.',
    ),
    'problem_unavailable': ('{name}: hozir mavjud emas.', '{name}: ҳозир мавжуд эмас.', '{name}: нет в наличии.', '{name}: not available now.'),
    'problem_quantity': ('{name}: sotuvda faqat {count} ta.', '{name}: сотувда фақат {count} та.', '{name}: доступно только {count} шт.', '{name}: only {count} ready to sell.'),
    'problem_max': ('Miqdor juda katta.', 'Миқдор жуда катта.', 'Слишком большое количество.', 'The quantity is too large.'),
    'ordered': (
        'Buyurtma qabul qilindi: {numbers}\nHolati o‘zgarsa, xabar yuboramiz.',
        'Буюртма қабул қилинди: {numbers}\nҲолати ўзгарса, хабар юборамиз.',
        'Заказ принят: {numbers}\nСообщим, когда статус изменится.',
        'Order placed: {numbers}\nWe will tell you when the status changes.',
    ),
    # orders
    'orders_title': ('Buyurtmalaringiz:', 'Буюртмаларингиз:', 'Ваши заказы:', 'Your orders:'),
    'no_orders': ('Hali buyurtma yo‘q.', 'Ҳали буюртма йўқ.', 'Заказов пока нет.', 'No orders yet.'),
    'order': ('Buyurtma {number}', 'Буюртма {number}', 'Заказ {number}', 'Order {number}'),
    'status': ('Holat', 'Ҳолат', 'Статус', 'Status'),
    'shop': ('Do‘kon', 'Дўкон', 'Магазин', 'Shop'),
    'status_new': ('yangi', 'янги', 'новый', 'new'),
    'status_accepted': ('do‘kon qabul qildi', 'дўкон қабул қилди', 'принят магазином', 'accepted by the shop'),
    'status_ready': ('tayyor', 'тайёр', 'готов', 'ready'),
    'status_done': ('yakunlandi', 'якунланди', 'завершён', 'done'),
    'status_cancelled': ('bekor qilindi', 'бекор қилинди', 'отменён', 'cancelled'),
    # staff and contact
    'new_order': ('🆕 Yangi buyurtma {number}', '🆕 Янги буюртма {number}', '🆕 Новый заказ {number}', '🆕 New order {number}'),
    'approval_request': (
        'Aksiya kanalga chiqarilsinmi?',
        'Акция каналга чиқарилсинми?',
        'Опубликовать акцию в канале?',
        'Post this promotion to the channel?',
    ),
    'approve': ('✅ Tasdiqlash', '✅ Тасдиқлаш', '✅ Одобрить', '✅ Approve'),
    'reject': ('❌ Rad etish', '❌ Рад этиш', '❌ Отклонить', '❌ Reject'),
    'approved': ('Tasdiqlandi. Kanalga yuborilmoqda.', 'Тасдиқланди. Каналга юборилмоқда.', 'Одобрено. Отправляется в канал.', 'Approved. It is being posted.'),
    'rejected': ('Rad etildi. Saytda qoladi.', 'Рад этилди. Сайтда қолади.', 'Отклонено. На сайте остаётся.', 'Rejected. It stays on the website.'),
    'already_decided': ('Bu aksiya bo‘yicha qaror qilingan.', 'Бу акция бўйича қарор қилинган.', 'По этой акции решение уже принято.', 'This promotion is already decided.'),
    'promo_changed': ('Aksiya matni o‘zgargan. Qaytadan ko‘ring: /promos', 'Акция матни ўзгарган. Қайтадан кўринг: /promos', 'Текст акции изменился. Проверьте ещё раз: /promos', 'The promotion text has changed. Look again: /promos'),
    'promo_ended': ('Aksiya muddati tugagan.', 'Акция муддати тугаган.', 'Срок акции истёк.', 'The promotion has ended.'),
    'no_channel': ('Kanal sozlanmagan (TELEGRAM_CHANNEL_ID).', 'Канал созланмаган (TELEGRAM_CHANNEL_ID).', 'Канал не настроен (TELEGRAM_CHANNEL_ID).', 'The channel is not set up (TELEGRAM_CHANNEL_ID).'),
    'no_pending': ('Tasdiq kutayotgan aksiya yo‘q.', 'Тасдиқ кутаётган акция йўқ.', 'Нет акций, ожидающих одобрения.', 'No promotions are waiting.'),
    'promo_posted': ('📢 Aksiyangiz kanalga chiqdi.', '📢 Акциянгиз каналга чиқди.', '📢 Ваша акция опубликована в канале.', '📢 Your promotion is posted in the channel.'),
    'promo_rejected': ('Aksiyangiz kanalga chiqarilmadi. Saytda ko‘rinadi.', 'Акциянгиз каналга чиқарилмади. Сайтда кўринади.', 'Ваша акция не опубликована в канале. На сайте она видна.', 'Your promotion was not posted to the channel. It is on the website.'),
    'menu_contact': ('✉️ Admin bilan aloqa', '✉️ Админ билан алоқа', '✉️ Связь с админом', '✉️ Contact the admin'),
    'contact_prompt': ('Xabaringizni yozing. U savdo markazi adminiga yetkaziladi.', 'Хабарингизни ёзинг. У савдо маркази админига етказилади.', 'Напишите сообщение. Оно будет передано администратору центра.', 'Write your message. It will go to the mall admin.'),
    'contact_sent': ('Xabaringiz adminga yuborildi.', 'Хабарингиз админга юборилди.', 'Сообщение отправлено администратору.', 'Your message was sent to the admin.'),
    'contact_limit': ('Juda ko‘p xabar. 10 daqiqadan keyin urinib ko‘ring.', 'Жуда кўп хабар. 10 дақиқадан кейин уриниб кўринг.', 'Слишком много сообщений. Попробуйте через 10 минут.', 'Too many messages. Try again in 10 minutes.'),
    'contact_nobody': ('Hozir bot orqali admin yo‘q. Savdo markazi telefoni: {phone}', 'Ҳозир бот орқали админ йўқ. Савдо маркази телефони: {phone}', 'Сейчас администратор недоступен в боте. Телефон центра: {phone}', 'No admin is available in the bot now. Mall phone: {phone}'),
    'admin_answer': ('✉️ Admin javobi:', '✉️ Админ жавоби:', '✉️ Ответ администратора:', '✉️ Answer from the admin:'),
    'answer_sent': ('Javob yuborildi.', 'Жавоб юборилди.', 'Ответ отправлен.', 'The answer was sent.'),
    'order_accept': ('✅ Qabul qilish', '✅ Қабул қилиш', '✅ Принять', '✅ Accept'),
    'order_cancel': ('❌ Bekor qilish', '❌ Бекор қилиш', '❌ Отменить', '❌ Cancel'),
    'confirm_cancel': ('Buyurtma bekor qilinsinmi? Buni qaytarib bo‘lmaydi.', 'Буюртма бекор қилинсинми? Буни қайтариб бўлмайди.', 'Отменить заказ? Это нельзя вернуть.', 'Cancel the order? This cannot be undone.'),
    'yes_cancel': ('Ha, bekor qilinsin', 'Ҳа, бекор қилинсин', 'Да, отменить', 'Yes, cancel it'),
    'order_moved': ('Buyurtma holati allaqachon o‘zgargan.', 'Буюртма ҳолати аллақачон ўзгарган.', 'Статус заказа уже изменён.', 'The order status has already changed.'),
    'updates_on': ('🔔 Buyurtma xabarlari: yoqilgan', '🔔 Буюртма хабарлари: ёқилган', '🔔 Уведомления о заказах: включены', '🔔 Order messages: on'),
    'updates_off': ('🔕 Buyurtma xabarlari: o‘chirilgan', '🔕 Буюртма хабарлари: ўчирилган', '🔕 Уведомления о заказах: выключены', '🔕 Order messages: off'),
    'your_id': ('Telegram ID: {id}', 'Telegram ID: {id}', 'Telegram ID: {id}', 'Telegram ID: {id}'),
}


def t(key, lang, **values):
    index = LANGUAGES.index(lang if lang in LANGUAGES else DEFAULT_LANGUAGE)
    text = TEXTS[key][index]
    return text.format(**values) if values else text
