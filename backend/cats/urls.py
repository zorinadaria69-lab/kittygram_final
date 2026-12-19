from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CatViewSet

router = DefaultRouter()
router.register("cats", CatViewSet, basename="cats")

urlpatterns = [
    path("", include(router.urls)),
]
