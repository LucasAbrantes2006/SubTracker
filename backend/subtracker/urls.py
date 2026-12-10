from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "SubTracker - Administração"
admin.site.site_title = "SubTracker"
admin.site.index_title = "Painel administrativo"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("api.urls")),
    path("", include("assinaturas.urls")),
]
