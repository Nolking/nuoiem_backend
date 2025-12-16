from django.urls import path
from .views import (
    PublicSchoolListView,
    PublicSchoolDetailView,
    SchoolChildCreateView,
    SchoolChildUpdateView,
    DonorChildrenBySchoolView,
    DonorChildDetailView,
)

urlpatterns = [
    # Public
    path("public/schools", PublicSchoolListView.as_view()),
    path("public/schools/<int:pk>", PublicSchoolDetailView.as_view()),

    # School
    path("school/children", SchoolChildCreateView.as_view()),
    path("school/children/<int:pk>", SchoolChildUpdateView.as_view()),

    # Donor
    path("donor/schools/<int:school_id>/children", DonorChildrenBySchoolView.as_view()),
    path("donor/children/<int:pk>", DonorChildDetailView.as_view()),
]
