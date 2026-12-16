from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from billetterie.admin_site import holi_admin_site


urlpatterns = [
    path("admin/", holi_admin_site.urls),
    path("", include("billetterie.urls")),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )