"""expense_tracker URL Configuration"""

from django.contrib import admin
from django.urls import include, path

from expenses import pwa_views

handler404 = "expenses.views.view_404"
handler500 = "expenses.views.view_500"

urlpatterns = [
    path("manifest.json", pwa_views.manifest, name="pwa-manifest"),
    path("sw.js", pwa_views.service_worker, name="pwa-sw"),
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("", include("expenses.urls")),
]