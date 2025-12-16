from rest_framework import generics
from rest_framework.permissions import AllowAny
from django_filters.rest_framework import DjangoFilterBackend

from .models import SchoolProfile, Child
from .serializers import (
    SchoolPublicListSerializer,
    SchoolPublicDetailSerializer,
    ChildCreateUpdateSerializer,
    ChildDonorSerializer,
)
from .permissions import IsSchool, IsDonor

# Public: School list + detail
class PublicSchoolListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = SchoolPublicListSerializer
    queryset = SchoolProfile.objects.filter(status="ACTIVE").order_by("organization_name")
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["province"]

class PublicSchoolDetailView(generics.RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = SchoolPublicDetailSerializer
    queryset = SchoolProfile.objects.filter(status="ACTIVE")

# School: create/update children (only own school)
class SchoolChildCreateView(generics.CreateAPIView):
    permission_classes = [IsSchool]
    serializer_class = ChildCreateUpdateSerializer

    def perform_create(self, serializer):
        school = self.request.user.school_profile
        serializer.save(school=school)

class SchoolChildUpdateView(generics.UpdateAPIView):
    permission_classes = [IsSchool]
    serializer_class = ChildCreateUpdateSerializer

    def get_queryset(self):
        return Child.objects.filter(school=self.request.user.school_profile)

# Donor: view children list by school + child detail
class DonorChildrenBySchoolView(generics.ListAPIView):
    permission_classes = [IsDonor]
    serializer_class = ChildDonorSerializer

    def get_queryset(self):
        school_id = self.kwargs["school_id"]
        return Child.objects.filter(school_id=school_id, is_active=True).order_by("full_name")

class DonorChildDetailView(generics.RetrieveAPIView):
    permission_classes = [IsDonor]
    serializer_class = ChildDonorSerializer
    queryset = Child.objects.filter(is_active=True)
