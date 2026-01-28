from __future__ import annotations

from celery import shared_task
from django.db import transaction
from django.utils import timezone

from .models import PayoutRequest


@shared_task
def process_payout(payout_id: int) -> None:
    """
    Deterministic payout processor.

    - Переводит заявку в статус processing (если она ещё pending)
    - Выполняет простую проверку бизнес-правил
    - Помечает заявку как completed или failed

    Любые неожиданные ошибки логируются и переводят заявку в статус failed.
    """

    try:
        with transaction.atomic():
            payout = (
                PayoutRequest.objects.select_for_update()
                .select_for_update()
                .get(pk=payout_id)
            )
            if payout.status != PayoutRequest.Status.PENDING:
                # Ничего не делаем, если заявка уже в другом статусе
                return
            payout.status = PayoutRequest.Status.PROCESSING
            payout.error_message = ""
            payout.updated_at = timezone.now()
            payout.save(update_fields=["status", "error_message", "updated_at"])

        # Бизнес‑правила (настоящая интеграция была бы здесь)
        # Пример: не обрабатываем слишком большие суммы.
        with transaction.atomic():
            payout = PayoutRequest.objects.select_for_update().get(pk=payout_id)
            if payout.amount > 1_000_000:
                payout.status = PayoutRequest.Status.FAILED
                payout.error_message = "Amount exceeds processing limit."
            else:
                payout.status = PayoutRequest.Status.COMPLETED
                payout.error_message = ""
            payout.updated_at = timezone.now()
            payout.save(update_fields=["status", "error_message", "updated_at"])
    except Exception as exc:  # noqa: BLE001
        with transaction.atomic():
            payout = PayoutRequest.objects.select_for_update().get(pk=payout_id)
            payout.status = PayoutRequest.Status.FAILED
            payout.error_message = f"Unexpected processing error: {exc}"
            payout.updated_at = timezone.now()
            payout.save(update_fields=["status", "error_message", "updated_at"])

