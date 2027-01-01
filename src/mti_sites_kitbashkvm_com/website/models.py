from django.db import models
from wagtail.admin.panels import FieldPanel
from wagtail.fields import StreamField
from wagtail.models import Page
from wagtail.search import index

from .blocks import BodyBlock


class HomePage(Page):
    store_url = models.URLField("store address", blank=True, help_text="Where BUY in the menu goes.")
    body = StreamField(BodyBlock())

    parent_page_types = ["wagtailcore.Page"]
    max_count = 1
    template = "website/page.html"
    search_fields = Page.search_fields + [index.SearchField("body")]
    content_panels = Page.content_panels + [FieldPanel("store_url"), FieldPanel("body")]


class ContentPage(Page):
    """Any other page. "Show in menus" on the Promote tab adds it to the site's menu."""

    menu_title = models.CharField(
        max_length=40, blank=True, help_text="Shorter name for the menu. Left blank, the title is used."
    )
    body = StreamField(BodyBlock())

    parent_page_types = ["website.HomePage", "website.ContentPage"]
    template = "website/page.html"
    search_fields = Page.search_fields + [index.SearchField("body")]
    content_panels = Page.content_panels + [FieldPanel("body")]
    promote_panels = Page.promote_panels + [FieldPanel("menu_title")]
