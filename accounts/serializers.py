from django.db import transaction
from rest_framework import serializers
from djoser.serializers import UserCreatePasswordRetypeSerializer, UserSerializer

from accounts.models import UserRole
from core.models import DonorProfile, SchoolProfile


class CustomUserSerializer(UserSerializer):
    """Output serializer for User responses."""
    class Meta(UserSerializer.Meta):
        fields = ("id", "email", "role", "is_email_verified")


class CustomUserCreatePasswordRetypeSerializer(UserCreatePasswordRetypeSerializer):
    # Role + profile fields: write-only (input only)
    role = serializers.ChoiceField(choices=[UserRole.DONOR, UserRole.SCHOOL], write_only=True)

    first_name = serializers.CharField(required=True, max_length=100, write_only=True)
    last_name = serializers.CharField(required=True, max_length=100, write_only=True)
    organization_name = serializers.CharField(required=False, allow_blank=True, max_length=255, write_only=True)
    representative = serializers.CharField(required=False, allow_blank=True, max_length=255, write_only=True)
    mobile_number = serializers.CharField(required=True, max_length=50, write_only=True)
    address = serializers.CharField(required=False, allow_blank=True, write_only=True)

    province = serializers.CharField(required=False, allow_blank=True, max_length=100, write_only=True)
    bank_name = serializers.CharField(required=False, allow_blank=True, max_length=150, write_only=True)
    bank_account_number = serializers.CharField(required=False, allow_blank=True, max_length=80, write_only=True)
    bank_account_holder = serializers.CharField(required=False, allow_blank=True, max_length=150, write_only=True)

    # NOTE: Meta.fields must include all declared fields (except re_password), but these are serializer fields,
    # not model fields, so it's valid.
    class Meta(UserCreatePasswordRetypeSerializer.Meta):
        fields = (
            "id",
            "email",
            "password",
            "role",
            "first_name",
            "last_name",
            "organization_name",
            "representative",
            "mobile_number",
            "address",
            "province",
            "bank_name",
            "bank_account_number",
            "bank_account_holder",
        )
        extra_kwargs = {"password": {"write_only": True}}

    PROFILE_KEYS = {
        "role",
        "first_name",
        "last_name",
        "organization_name",
        "representative",
        "mobile_number",
        "address",
        "province",
        "bank_name",
        "bank_account_number",
        "bank_account_holder",
    }

    def validate(self, attrs):
        # Validate your role rules first
        role = attrs.get("role")
        if role not in (UserRole.DONOR, UserRole.SCHOOL):
            raise serializers.ValidationError({"role": "Only DONOR or SCHOOL can register via this endpoint."})

        if role == UserRole.SCHOOL and not attrs.get("province"):
            raise serializers.ValidationError({"province": "Province is required for SCHOOL registration."})

        # Strip profile fields before Djoser validates User(**attrs)
        user_attrs = {k: v for k, v in attrs.items() if k not in self.PROFILE_KEYS}
        validated_user_attrs = super().validate(user_attrs)

        # Merge back profile fields for create()
        validated_user_attrs.update({k: v for k, v in attrs.items() if k in self.PROFILE_KEYS})
        return validated_user_attrs

    @transaction.atomic
    def create(self, validated_data):
        role = validated_data.pop("role")

        profile_data = {
            "first_name": validated_data.pop("first_name"),
            "last_name": validated_data.pop("last_name"),
            "organization_name": validated_data.pop("organization_name", ""),
            "representative": validated_data.pop("representative", ""),
            "mobile_number": validated_data.pop("mobile_number"),
            "address": validated_data.pop("address", ""),
        }

        school_only = {
            "province": validated_data.pop("province", ""),
            "bank_name": validated_data.pop("bank_name", ""),
            "bank_account_number": validated_data.pop("bank_account_number", ""),
            "bank_account_holder": validated_data.pop("bank_account_holder", ""),
        }

        user = super().create(validated_data)  # create User with email/password

        user.role = role
        user.is_email_verified = False
        user.save(update_fields=["role", "is_email_verified"])

        if role == UserRole.DONOR:
            DonorProfile.objects.create(user=user, **profile_data)
        else:
            SchoolProfile.objects.create(user=user, **profile_data, **school_only)

        return user
