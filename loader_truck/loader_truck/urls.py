from django.contrib import admin
from django.urls import path, include

from catalog.views import public_search  


urlpatterns = [
    path("admin/", admin.site.urls),

    path("", public_search, name="public_search"),

    path(
        "",
        include(("catalog.urls", "catalog"), namespace="catalog"),
    ),

    path("accounts/", include("allauth.urls")),
]
