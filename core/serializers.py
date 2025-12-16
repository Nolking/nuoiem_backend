from rest_framework import serializers
from .models import SchoolProfile, Child

class SchoolPublicListSerializer(serializers.ModelSerializer):
    class Meta:
        model = SchoolProfile
        fields = ["id", "organization_name", "province", "address", "status"]

class SchoolPublicDetailSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = SchoolProfile
        fields = [
            "id", "organization_name", "province", "address", "status",
            "first_name", "last_name", "representative", "mobile_number", "email",
            "bank_name", "bank_account_number", "bank_account_holder",
        ]


class ChildCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Child
        fields = ["id", "full_name", "notes", "target_amount", "is_active"]

class ChildDonorSerializer(serializers.ModelSerializer):
    school_id = serializers.IntegerField(source="school.id", read_only=True)
    school_name = serializers.CharField(source="school.organization_name", read_only=True)
    is_sponsored = serializers.SerializerMethodField()

    class Meta:
        model = Child
        fields = ["id", "full_name", "notes", "target_amount", "is_active", "school_id", "school_name", "is_sponsored"]

    def get_is_sponsored(self, obj):
        return hasattr(obj, "sponsorship") and obj.sponsorship.status == "ACTIVE"
