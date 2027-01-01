import re
import shutil
import tempfile
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from wagtail.models import Page

from ..models import ContentPage, HomePage


class SiteTests(TestCase):
    @classmethod
    def setUpClass(cls):
        media = tempfile.mkdtemp()
        cls.addClassCleanup(shutil.rmtree, media, ignore_errors=True)
        cls.enterClassContext(override_settings(MEDIA_ROOT=media))
        super().setUpClass()

    @classmethod
    def setUpTestData(cls):
        call_command("import_content", stdout=mock.Mock())

    def setUp(self):
        cache.clear()

    def test_every_page_renders_with_one_h1_and_described_images(self):
        pages = Page.objects.live().filter(depth__gt=1)
        self.assertEqual(pages.count(), 5)
        for page in pages:
            with self.subTest(page=page.title):
                html = self.client.get(page.url).content.decode()
                self.assertEqual(html.count("<h1"), 1)
                self.assertNotIn('alt=""', html)

    def test_import_again_changes_nothing(self):
        call_command("import_content", stdout=mock.Mock())
        self.assertEqual(HomePage.objects.count(), 1)

    def test_menu_lists_pages_and_marks_the_current_one(self):
        response = self.client.get("/assembly-guide/")
        menu = re.search(r'<nav id="menu".*?</nav>', response.content.decode(), re.S)[0]
        names = re.findall(r">([^<>]+)</a>", menu)
        self.assertEqual(names, ["Home", "BUY", "Get Started", "Web Controller", "DIY", "About"])
        self.assertContains(response, '<a href="/assembly-guide/" aria-current="page">DIY</a>', html=True)

    def test_addresses_match_the_original_site(self):
        for path in ["/", "/getting-started/", "/controller/", "/assembly-guide/", "/about/"]:
            self.assertEqual(self.client.get(path).status_code, 200, path)

    def test_page_added_in_the_admin_shows_its_title(self):
        page = ContentPage(title="Plain", slug="plain", body=[("text", "<p>Words</p>")])
        HomePage.objects.get().add_child(instance=page)
        self.assertContains(self.client.get("/plain/"), "<h1>Plain</h1>")

    def test_service_urls(self):
        self.assertEqual(self.client.get("/healthz").content, b"development")
        self.assertContains(self.client.get("/robots.txt"), "Disallow: /admin/")
        self.assertContains(self.client.get("/sitemap.xml"), "/assembly-guide/")
        self.assertEqual(self.client.get("/missing/").status_code, 404)

    def test_pages_open_in_the_editor(self):
        self.client.force_login(get_user_model().objects.create_superuser("editor", password="x"))
        for page in Page.objects.filter(depth__gt=1):
            response = self.client.get(reverse("wagtailadmin_pages:edit", args=[page.pk]))
            self.assertEqual(response.status_code, 200)

    def test_sign_in_attempts_are_limited(self):
        url = reverse("wagtailadmin_login")
        codes = [self.client.post(url, {"username": "a", "password": "b"}).status_code for _ in range(11)]
        self.assertEqual((codes[9], codes[10]), (200, 429))
