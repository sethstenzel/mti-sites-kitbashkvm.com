from django import template
from wagtail.models import Site

from ..models import ContentPage, HomePage

register = template.Library()


@register.simple_tag(takes_context=True)
def main_menu(context):
    """Home, the store, then Home's "Show in menus" children, with the current section marked."""
    request = context.get("request")
    site = Site.find_for_request(request) if request else None
    home = HomePage.objects.filter(pk=site.root_page_id).first() if site else None
    if not home:
        return []
    menu = [{"title": "Home", "url": "/", "active": request.path == "/"}]
    if home.store_url:
        menu.append({"title": "BUY", "url": home.store_url, "active": False})
    for page in ContentPage.objects.child_of(home).live().in_menu():
        url = page.get_url(request)
        menu.append(
            {"title": page.menu_title or page.title, "url": url, "active": request.path.startswith(url)}
        )
    return menu
