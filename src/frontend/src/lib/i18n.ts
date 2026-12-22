import type { Lang } from './api'

// Interface texts in the 4 site languages. Content (shop names, texts) comes from the API.
// Keys are in English; values are per language.
export const LANGUAGES: { value: Lang; label: string }[] = [
  { value: 'uz-lat', label: 'O‘zbekcha' },
  { value: 'uz-cyr', label: 'Ўзбекча' },
  { value: 'ru', label: 'Русский' },
  { value: 'en', label: 'English' },
]

const T = {
  siteName: { 'uz-lat': 'Savdo markazi', 'uz-cyr': 'Савдо маркази', ru: 'Торговый центр', en: 'Shopping mall' },
  home: { 'uz-lat': 'Bosh sahifa', 'uz-cyr': 'Бош саҳифа', ru: 'Главная', en: 'Home' },
  catalog: { 'uz-lat': 'Do‘konlar', 'uz-cyr': 'Дўконлар', ru: 'Магазины', en: 'Shops' },
  search: { 'uz-lat': 'Do‘kon yoki mahsulot qidirish', 'uz-cyr': 'Дўкон ёки маҳсулот қидириш', ru: 'Поиск магазина или товара', en: 'Search shops or products' },
  searchButton: { 'uz-lat': 'Qidirish', 'uz-cyr': 'Қидириш', ru: 'Искать', en: 'Search' },
  onlyThisLanguage: { 'uz-lat': 'Faqat shu tilda qidirish', 'uz-cyr': 'Фақат шу тилда қидириш', ru: 'Искать только на этом языке', en: 'Search only in this language' },
  allCategories: { 'uz-lat': 'Barcha kategoriyalar', 'uz-cyr': 'Барча категориялар', ru: 'Все категории', en: 'All categories' },
  allFloors: { 'uz-lat': 'Barcha qavatlar', 'uz-cyr': 'Барча қаватлар', ru: 'Все этажи', en: 'All floors' },
  floor: { 'uz-lat': 'Qavat', 'uz-cyr': 'Қават', ru: 'Этаж', en: 'Floor' },
  noResults: { 'uz-lat': 'Hech narsa topilmadi.', 'uz-cyr': 'Ҳеч нарса топилмади.', ru: 'Ничего не найдено.', en: 'Nothing found.' },
  loading: { 'uz-lat': 'Yuklanmoqda…', 'uz-cyr': 'Юкланмоқда…', ru: 'Загрузка…', en: 'Loading…' },
  error: { 'uz-lat': 'Xatolik yuz berdi', 'uz-cyr': 'Хатолик юз берди', ru: 'Произошла ошибка', en: 'Something went wrong' },
  hours: { 'uz-lat': 'Ish vaqti', 'uz-cyr': 'Иш вақти', ru: 'Часы работы', en: 'Opening hours' },
  phone: { 'uz-lat': 'Telefon', 'uz-cyr': 'Телефон', ru: 'Телефон', en: 'Phone' },
  telegram: { 'uz-lat': 'Telegram', 'uz-cyr': 'Telegram', ru: 'Telegram', en: 'Telegram' },
  instagram: { 'uz-lat': 'Instagram', 'uz-cyr': 'Instagram', ru: 'Instagram', en: 'Instagram' },
  website: { 'uz-lat': 'Sayt', 'uz-cyr': 'Сайт', ru: 'Сайт', en: 'Website' },
  promotions: { 'uz-lat': 'Akciyalar', 'uz-cyr': 'Акциялар', ru: 'Акции', en: 'Promotions' },
  products: { 'uz-lat': 'Mahsulot va xizmatlar', 'uz-cyr': 'Маҳсулот ва хизматлар', ru: 'Товары и услуги', en: 'Products and services' },
  photos: { 'uz-lat': 'Rasmlar', 'uz-cyr': 'Расмлар', ru: 'Фото', en: 'Photos' },
  mallPosts: { 'uz-lat': 'Savdo markazi Instagram', 'uz-cyr': 'Савдо маркази Instagram', ru: 'Instagram торгового центра', en: 'Mall on Instagram' },
  showOnMap: { 'uz-lat': 'Xaritada ko‘rish', 'uz-cyr': 'Харитада кўриш', ru: 'Показать на карте', en: 'Show on map' },
  floorMap: { 'uz-lat': 'Qavat xaritasi', 'uz-cyr': 'Қават харитаси', ru: 'Карта этажа', en: 'Floor map' },
  mapMissing: { 'uz-lat': 'Bu qavat xaritasi hali yuklanmagan.', 'uz-cyr': 'Бу қават харитаси ҳали юкланмаган.', ru: 'Карта этажа ещё не загружена.', en: 'The map of this floor is not uploaded yet.' },
  back: { 'uz-lat': 'Orqaga', 'uz-cyr': 'Орқага', ru: 'Назад', en: 'Back' },
  available: { 'uz-lat': 'Sotuvda', 'uz-cyr': 'Сотувда', ru: 'В наличии', en: 'Available' },
  unavailable: { 'uz-lat': 'Mavjud emas', 'uz-cyr': 'Мавжуд эмас', ru: 'Нет в наличии', en: 'Not available' },
  askShop: { 'uz-lat': 'Narxini do‘kondan so‘rang', 'uz-cyr': 'Нархини дўкондан сўранг', ru: 'Уточните цену в магазине', en: 'Ask the shop for the price' },
  priceFrom: { 'uz-lat': 'dan', 'uz-cyr': 'дан', ru: 'от', en: 'from' },
  sum: { 'uz-lat': 'so‘m', 'uz-cyr': 'сўм', ru: 'сум', en: 'UZS' },
  kindService: { 'uz-lat': 'Xizmat', 'uz-cyr': 'Хизмат', ru: 'Услуга', en: 'Service' },
  until: { 'uz-lat': 'gacha', 'uz-cyr': 'гача', ru: 'до', en: 'until' },
  discount: { 'uz-lat': 'chegirma', 'uz-cyr': 'чегирма', ru: 'скидка', en: 'discount' },
  video: { 'uz-lat': 'Video', 'uz-cyr': 'Видео', ru: 'Видео', en: 'Video' },
  post: { 'uz-lat': 'Post', 'uz-cyr': 'Пост', ru: 'Пост', en: 'Post' },
} as const

export type TextKey = keyof typeof T

export function tr(key: TextKey, lang: Lang): string {
  return T[key][lang]
}
