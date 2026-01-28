from __future__ import annotations

import uuid

from django.db import models


class PayoutRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"

    class Currency(models.TextChoices):
        RUB = "RUB", "Russian Ruble"
        USD = "USD", "US Dollar"
        EUR = "EUR", "Euro"

    id = models.BigAutoField(primary_key=True)
    external_id = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True,
        help_text="Public identifier for external systems.",
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(
        max_length=3,
        choices=Currency.choices,
        default=Currency.RUB,
        help_text="Payout currency (ISO 4217).",
    )
    recipient_details = models.CharField(
        max_length=255,
        help_text="Recipient payment details (card/IBAN/phone/etc.).",
    )
    status = models.CharField(
        max_length=32,
        choices=Status.choices,
        default=Status.PENDING,
    )
    error_message = models.TextField(blank=True)
    comment = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "payout_requests"
        ordering = ("-created_at",)

    def __str__(self) -> str:
        return f"Payout #{self.pk} ({self.amount}) - {self.status}"

