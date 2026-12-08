"""URL-имена, которые используют шаблоны tables в тестах."""

from django.http import HttpResponse
from django.urls import path


def _ok(request, **kwargs):
    return HttpResponse("ok")


urlpatterns = [
    path("prefix/<uuid:uuid>/", _ok, name="prefix_detail"),
    path("modal/<uuid:uuid>/", _ok, name="modal_view"),
    path("group/<int:pk>/", _ok, name="group_modal"),
]
