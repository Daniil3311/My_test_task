from __future__ import annotations

from rest_framework import mixins, viewsets

from .models import PayoutRequest
from .serializers import (
    PayoutRequestCreateSerializer,
    PayoutRequestSerializer,
    PayoutRequestUpdateSerializer,
)
from .tasks import process_payout


class PayoutRequestViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """
    Simple read/write API for payout requests.

    - POST /api/payouts/  -> create payout request, enqueue Celery task
    - GET  /api/payouts/  -> list all payout requests
    - GET  /api/payouts/{id}/ -> retrieve payout by numeric id
    """

    queryset = PayoutRequest.objects.all()

    def get_serializer_class(self):
        if self.action == "create":
            return PayoutRequestCreateSerializer
        if self.action in {"update", "partial_update"}:
            return PayoutRequestUpdateSerializer
        return PayoutRequestSerializer

    def perform_create(self, serializer: PayoutRequestCreateSerializer) -> None:
        payout = serializer.save()
        # Launch async processing
        process_payout.delay(payout.id)

