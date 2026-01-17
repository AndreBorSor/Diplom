# catalog/urls.py

from django.urls import path
from . import views

app_name = "catalog"

urlpatterns = [
    path(
        "cabinet/",
        views.CabinetView.as_view(),
        name="cabinet",
    ),

    path(
        "machines/<int:pk>/",
        views.MachineDetailView.as_view(),
        name="machine-detail",
    ),
    path(
        "machines/create/",
        views.MachineCreateView.as_view(),
        name="machine-create",
    ),
    path(
        "machines/<int:pk>/edit/",
        views.MachineUpdateView.as_view(),
        name="machine-edit",
    ),

    path(
        "maintenances/<int:pk>/",
        views.MaintenanceDetailView.as_view(),
        name="maintenance-detail",
    ),
    path(
        "maintenances/create/",
        views.MaintenanceCreateView.as_view(),
        name="maintenance-create",
    ),
    path(
        "maintenances/<int:pk>/edit/",
        views.MaintenanceUpdateView.as_view(),
        name="maintenance-edit",
    ),

    path(
        "complaints/create/",
        views.ComplaintCreateView.as_view(),
        name="complaint-create",
    ),
    path(
        "complaints/<int:pk>/edit/",
        views.ComplaintUpdateView.as_view(),
        name="complaint-edit",
    ),

    path(
        "property/<str:prop_type>/<int:pk>/",
        views.PropertyDetailView.as_view(),
        name="property-detail",
    ),
]
