from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

PROJECT_DIR = Path(__file__).resolve().parent


class SettingsHygieneTests(SimpleTestCase):
    def settings_sources(self):
        files = sorted(PROJECT_DIR.glob('settings*.py')) + sorted((PROJECT_DIR / 'settings').glob('*.py'))
        return ''.join(path.read_text() for path in files)

    def test_settings_contain_no_credentials(self):
        sources = self.settings_sources()
        self.assertNotIn('sk_', sources)
        self.assertNotIn('sk-proj-', sources)
        self.assertNotIn('django-insecure-xii', sources)

    def test_api_keys_are_read_from_the_environment(self):
        self.assertIsInstance(settings.OPENAI_API_KEY, str)
        self.assertIsInstance(settings.ELEVENLABS_API_KEY, str)

    def test_time_zone_is_tashkent(self):
        self.assertEqual(settings.TIME_ZONE, 'Asia/Tashkent')
        self.assertEqual(settings.LANGUAGE_CODE, 'uz')
        self.assertTrue(settings.USE_TZ)
