from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import JobApplicationForm
from .models import JobApplication

from django.db.models import Count
from django.db.models.functions import TruncWeek

from django.http import HttpResponse
from openpyxl import Workbook

def dashboard(request):
    apps = JobApplication.objects.all()

    status_names = dict(JobApplication.Status.choices)
    by_status = apps.values("status").annotate(n=Count("id")).order_by("status")

    by_week = (
        apps.annotate(week=TruncWeek("applied_date"))
        .values("week")
        .annotate(n=Count("id"))
        .order_by("week")
    )

    chart_data = {
        "status_labels": [status_names[row["status"]] for row in by_status],
        "status_counts": [row["n"] for row in by_status],
        "week_labels": [row["week"].strftime("%b %d") for row in by_week],
        "week_counts": [row["n"] for row in by_week],
    }

    return render(request, "applications/dashboard.html", {
        "total": apps.count(),
        "in_progress": apps.filter(status__in=["applied", "oa", "interview"]).count(),
        "offers": apps.filter(status="offer").count(),
        "rejected": apps.filter(status="rejected").count(),
        "chart_data": chart_data,
    })


def application_list(request):
    applications = JobApplication.objects.select_related("company")

    status = request.GET.get("status")
    if status:
        applications = applications.filter(status=status)

    return render(request, "applications/application_list.html", {
        "applications": applications,
        "statuses": JobApplication.Status.choices,
        "current_status": status,
    })


def application_create(request):
    if request.method == "POST":
        form = JobApplicationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Application added.")
            return redirect("applications:application_list")
    else:
        form = JobApplicationForm()

    return render(request, "applications/application_form.html", {
        "form": form,
        "title": "Add Application",
    })


def application_update(request, pk):
    application = get_object_or_404(JobApplication, pk=pk)

    if request.method == "POST":
        form = JobApplicationForm(request.POST, instance=application)
        if form.is_valid():
            form.save()
            messages.success(request, "Application updated.")
            return redirect("applications:application_list")
    else:
        form = JobApplicationForm(instance=application)

    return render(request, "applications/application_form.html", {
        "form": form,
        "title": "Edit Application",
    })

def export_xlsx(request):
    wb = Workbook()
    ws = wb.active
    ws.title = "Applications"

    ws.append(["Company", "City", "Job Title", "Applied Date", "Status", "Notes"])

    for app in JobApplication.objects.select_related("company"):
        ws.append([
            app.company.name,
            app.company.city,
            app.job_title,
            app.applied_date,
            app.get_status_display(),
            app.notes,
        ])

    for col, width in zip("ABCDEF", [20, 12, 30, 14, 18, 40]):
        ws.column_dimensions[col].width = width

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="applications.xlsx"'
    wb.save(response)
    return response