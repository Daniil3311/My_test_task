from __future__ import annotations

from django.contrib import admin

from .models import PayoutRequest


@admin.register(PayoutRequest)
class PayoutRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "external_id", "recipient", "amount", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("external_id", "recipient")
    readonly_fields = ("external_id", "created_at", "updated_at")

