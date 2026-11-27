"""expense_tracker URL Configuration"""

from django.contrib import admin
from django.urls import include, path

handler404 = "expenses.views.view_404"
handler500 = "expenses.views.view_500"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("", include("expenses.urls")),
]