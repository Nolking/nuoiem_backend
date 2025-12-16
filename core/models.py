# Create your models here.
from django.conf import settings
from django.db import models

class TimestampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        abstract = True

class DonorProfile(TimestampedModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="donor_profile")

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    organization_name = models.CharField(max_length=255, blank=True)
    representative = models.CharField(max_length=255, blank=True)

    mobile_number = models.CharField(max_length=50)
    address = models.TextField(blank=True)

    def __str__(self):
        return f"Donor: {self.first_name} {self.last_name}"

class SchoolStatus(models.TextChoices):
    PENDING = "PENDING", "Pending"
    ACTIVE = "ACTIVE", "Active"
    REJECTED = "REJECTED", "Rejected"

class SchoolProfile(TimestampedModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="school_profile")

    first_name = models.CharField(max_length=100)   # contact person
    last_name = models.CharField(max_length=100)

    organization_name = models.CharField(max_length=255, blank=True)  # school/org name
    representative = models.CharField(max_length=255, blank=True)

    mobile_number = models.CharField(max_length=50)
    address = models.TextField(blank=True)

    province = models.CharField(max_length=100, db_index=True)

    # Public per your requirement
    bank_name = models.CharField(max_length=150, blank=True)
    bank_account_number = models.CharField(max_length=80, blank=True)
    bank_account_holder = models.CharField(max_length=150, blank=True)

    status = models.CharField(max_length=10, choices=SchoolStatus.choices, default=SchoolStatus.PENDING)

    def __str__(self):
        return f"School: {self.organization_name or (self.first_name + ' ' + self.last_name)}"

class Child(TimestampedModel):
    school = models.ForeignKey(SchoolProfile, on_delete=models.CASCADE, related_name="children")

    full_name = models.CharField(max_length=200)
    notes = models.TextField(blank=True)

    # Amount is set by school
    target_amount = models.DecimalField(max_digits=12, decimal_places=2)

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Child: {self.full_name} ({self.school_id})"

class SponsorshipStatus(models.TextChoices):
    ACTIVE = "ACTIVE", "Active"
    ENDED = "ENDED", "Ended"

class Sponsorship(TimestampedModel):
    """
    Enforces: each child has at most one donor at a time
    (OneToOne child is the simplest and strongest DB-level constraint).
    """
    child = models.OneToOneField(Child, on_delete=models.CASCADE, related_name="sponsorship")
    donor = models.ForeignKey(DonorProfile, on_delete=models.CASCADE, related_name="sponsorships")
    status = models.CharField(max_length=10, choices=SponsorshipStatus.choices, default=SponsorshipStatus.ACTIVE)

    # Optional: store amount snapshot; or always read child.target_amount
    amount = models.DecimalField(max_digits=12, decimal_places=2)

    def save(self, *args, **kwargs):
        if not self.amount:
            self.amount = self.child.target_amount
        super().save(*args, **kwargs)
