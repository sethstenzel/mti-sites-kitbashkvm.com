from django.conf import settings
from django.db import connection
from django.http import HttpResponse


def healthz(request):
    """Names the running release once the database answers. deploy.sh waits for this."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM website_homepage")
    return HttpResponse(settings.RELEASE, content_type="text/plain")


def robots_txt(request):
    sitemap = request.build_absolute_uri("/sitemap.xml")
    return HttpResponse(f"User-agent: *\nDisallow: /admin/\nSitemap: {sitemap}\n", content_type="text/plain")
