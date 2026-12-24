from string import Formatter

from django.test import TestCase

from core.bot_lang import guess_language, language_for, set_language
from core.bot_texts import LANGUAGES, TEXTS


def fields(text):
    return {name for _, name, _, _ in Formatter().parse(text) if name}


class BotTextTests(TestCase):
    def test_every_text_has_four_languages_with_the_same_placeholders(self):
        for key, texts in TEXTS.items():
            with self.subTest(key=key):
                self.assertEqual(len(texts), len(LANGUAGES))
                self.assertTrue(all(texts))
                self.assertEqual(len({frozenset(fields(text)) for text in texts}), 1)


class BotLanguageTests(TestCase):
    def test_first_guess_then_saved_choice(self):
        self.assertEqual(guess_language('ru-RU'), 'ru')
        self.assertEqual(guess_language(None), 'uz-lat')
        self.assertEqual(language_for(5, 'en'), 'en')
        self.assertTrue(set_language(5, 'uz-cyr'))
        self.assertEqual(language_for(5, 'en'), 'uz-cyr')

    def test_unknown_language_is_refused(self):
        self.assertFalse(set_language(5, 'fr'))
        self.assertEqual(language_for(5), 'uz-lat')
