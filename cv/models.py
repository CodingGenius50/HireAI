
from django.db import models
from django.conf import settings


class CV(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="cv",
    )

    # Personal information
    name = models.CharField(max_length=150, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    phone = models.CharField(max_length=30, blank=True, default="")
    address = models.CharField(max_length=255, blank=True, default="")
    department = models.CharField(max_length=150, blank=True, default="")

    # CV sections
    summary = models.TextField(blank=True, default="")
    education = models.TextField(null=True, blank=True)
    skills = models.TextField(null=True, blank=True)
    projects = models.TextField(blank=True, default="")
    experience = models.TextField(null=True, blank=True)
    languages = models.TextField(blank=True, default="")

    # Original uploaded CV — used for AI analysis/interviews
    file = models.FileField(
        upload_to="cvs/",
        blank=True,
        null=True,
    )

    # Generated professional CV PDF — kept separate from uploaded CV
    generated_file = models.FileField(
        upload_to="generated_cvs/",
        blank=True,
        null=True,
    )

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} CV"
