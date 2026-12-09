from django.db import models
from django.utils import timezone


class Company(models.Model):
    name = models.CharField(max_length=100, unique=True)
    city = models.CharField(max_length=50, blank=True)
    website = models.URLField(blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "companies"

    def __str__(self):
        return self.name


class JobApplication(models.Model):
    class Status(models.TextChoices):
        APPLIED = "applied", "Applied"
        OA = "oa", "Online Assessment"
        INTERVIEW = "interview", "Interviewing"
        OFFER = "offer", "Offer"
        REJECTED = "rejected", "Rejected"
        WITHDRAWN = "withdrawn", "Withdrawn"

    company = models.ForeignKey(
        Company, on_delete=models.CASCADE, related_name="applications"
    )
    job_title = models.CharField(max_length=100)
    applied_date = models.DateField(default=timezone.localdate)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.APPLIED
    )
    notes = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-applied_date"]

    def __str__(self):
        return f"{self.company} - {self.job_title}"
