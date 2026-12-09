from django.contrib import admin
from django.db.models import Count

from .models import Company, JobApplication


class JobApplicationInline(admin.TabularInline):
    model = JobApplication
    extra = 0
    fields = ("job_title", "applied_date", "status")


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "app_count")
    search_fields = ("name", "city")
    inlines = [JobApplicationInline]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(n=Count("applications"))

    @admin.display(description="Applications", ordering="n")
    def app_count(self, obj):
        return obj.n


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ("company", "job_title", "applied_date", "status", "updated_at")
    list_filter = ("status", "applied_date", "company__city")
    list_editable = ("status",)
    search_fields = ("company__name", "job_title", "notes")
    date_hierarchy = "applied_date"
    autocomplete_fields = ("company",)
