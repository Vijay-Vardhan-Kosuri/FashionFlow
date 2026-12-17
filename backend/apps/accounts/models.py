from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedModel


class UserProfile(TimeStampedModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    avatar_url = models.URLField(blank=True, default="")
    bio = models.TextField(blank=True, default="")
    department = models.CharField(max_length=100, blank=True, default="")
    designation = models.CharField(max_length=100, blank=True, default="")
    address = models.TextField(blank=True, default="")
    city = models.CharField(max_length=100, blank=True, default="")
    state = models.CharField(max_length=100, blank=True, default="")
    country = models.CharField(max_length=100, default="India")
    postal_code = models.CharField(max_length=20, blank=True, default="")

    class Meta:
        db_table = "user_profiles"


class EmployeeRecord(TimeStampedModel):
    EMPLOYMENT_STATUS = [
        ("active", "Active"),
        ("on_leave", "On Leave"),
        ("suspended", "Suspended"),
        ("terminated", "Terminated"),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="employee_record")
    employee_code = models.CharField(max_length=40, unique=True, db_index=True)
    department = models.CharField(max_length=100, default="Operations")
    designation = models.CharField(max_length=100, default="Associate")
    hire_date = models.DateField(null=True, blank=True)
    salary = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=EMPLOYMENT_STATUS, default="active")
    store = models.ForeignKey("rbac.Store", on_delete=models.SET_NULL, null=True, blank=True, related_name="employees")

    class Meta:
        db_table = "employee_records"
        ordering = ["employee_code"]


class ApplicationSetting(TimeStampedModel):
    key = models.CharField(max_length=120, unique=True, db_index=True)
    value = models.JSONField(default=dict)
    category = models.CharField(max_length=60, default="general", db_index=True)
    description = models.TextField(blank=True, default="")
    is_public = models.BooleanField(default=False)
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="updated_settings",
    )

    class Meta:
        db_table = "application_settings"
        ordering = ["category", "key"]

    def __str__(self):
        return self.key
