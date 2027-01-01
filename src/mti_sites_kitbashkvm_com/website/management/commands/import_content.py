"""Load the starting pages from seed/pages.json."""

import json
from pathlib import Path

from django.core.files.images import ImageFile
from django.core.management.base import BaseCommand
from django.db import transaction
from wagtail.images.models import Image
from wagtail.models import Page, Site

from ...models import ContentPage, HomePage

SEED_DIR = Path(__file__).resolve().parents[2] / "seed"


class Command(BaseCommand):
    help = "Create the site's pages. Does nothing if they already exist."

    @transaction.atomic
    def handle(self, **options):
        if HomePage.objects.exists():
            self.stdout.write("Content is already loaded; nothing to do.")
            return
        data = json.loads((SEED_DIR / "pages.json").read_text(encoding="utf-8"))
        self.images = {name: self.add_image(name, alt) for name, alt in data["images"].items()}

        root = Page.get_first_root_node()
        # Wagtail's own "Welcome" page, which also removes its placeholder Site.
        root.get_children().filter(slug="home").delete()
        root.refresh_from_db()

        home = self.add_page(root, HomePage, data["home"])
        Site.objects.create(
            hostname="kitbashkvm.com", port=443, site_name="KitBash KVM", root_page=home, is_default_site=True
        )
        for page in data["pages"]:
            self.add_page(home, ContentPage, page)
        self.stdout.write(self.style.SUCCESS("Content loaded."))

    def add_page(self, parent, model, fields):
        body = [{"type": kind, "value": self.with_images(value)} for kind, value in fields.pop("body")]
        page = parent.add_child(instance=model(body=json.dumps(body), **fields))
        # A first revision gives later edits in the admin something to compare against.
        page.save_revision().publish()
        return page

    def with_images(self, value):
        """Swap {"$image": file name} for the value an ImageBlock stores."""
        if isinstance(value, list):
            return [self.with_images(item) for item in value]
        if not isinstance(value, dict):
            return value
        if "$image" in value:
            image = self.images[value["$image"]]
            return {"image": image.pk, "alt_text": image.description, "decorative": False}
        return {key: self.with_images(item) for key, item in value.items()}

    def add_image(self, name, alt):
        with (SEED_DIR / "images" / name).open("rb") as file:
            return Image.objects.create(title=alt, description=alt, file=ImageFile(file, name=name))
