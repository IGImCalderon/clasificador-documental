from django.urls import path

from . import views


urlpatterns = [
    path("", views.index, name="index"),
    path("progreso/", views.progress, name="progress"),
    path("estado/", views.status, name="status"),
    path("descarga/<str:token>/", views.download, name="download"),
]

handler400 = views.bad_request

