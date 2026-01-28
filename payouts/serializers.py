from __future__ import annotations

from rest_framework import serializers

from .models import PayoutRequest


class PayoutRequestCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = PayoutRequest
        fields = (
            "id",
            "external_id",
            "amount",
            "currency",
            "recipient_details",
            "comment",
            "status",
            "created_at",
        )
        read_only_fields = ("id", "external_id", "status", "created_at")

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be positive.")
        return value

    def validate_recipient_details(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Recipient details must not be empty.")
        if len(value) < 4:
            raise serializers.ValidationError("Recipient details are too short.")
        return value


class PayoutRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = PayoutRequest
        fields = (
            "id",
            "external_id",
            "amount",
            "currency",
            "recipient_details",
            "status",
            "error_message",
            "comment",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "external_id",
            "amount",
            "currency",
            "recipient_details",
            "created_at",
            "updated_at",
        )


class PayoutRequestUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = PayoutRequest
        fields = ("status", "comment")

    def validate_status(self, value: str) -> str:
        instance: PayoutRequest = self.instance
        if instance is None:
            return value

        # Простейшие ограничения переходов статусов
        terminal_statuses = {
            PayoutRequest.Status.COMPLETED,
            PayoutRequest.Status.FAILED,
        }
        if instance.status in terminal_statuses and value != instance.status:
            raise serializers.ValidationError(
                f"Cannot change status once it is {instance.status}."
            )
        return value

