from __future__ import annotations

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import PayoutRequestViewSet

router = DefaultRouter()
router.register(r"payouts", PayoutRequestViewSet, basename="payout")

urlpatterns = [
    path("", include(router.urls)),
]

