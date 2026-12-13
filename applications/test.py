from datetime import date
from io import BytesIO

import pytest
from django.urls import reverse
from openpyxl import load_workbook

from .models import Company, JobApplication


@pytest.fixture
def company():
    return Company.objects.create(name="Tencent", city="Shenzhen")


@pytest.mark.django_db
def test_create_application(client, company):
    response = client.post(reverse("applications:application_create"), {
        "company": company.pk,
        "job_title": "AI Product Manager",
        "applied_date": "2026-10-01",
        "status": "applied",
        "notes": "",
    })
    assert response.status_code == 302
    assert JobApplication.objects.filter(job_title="AI Product Manager").exists()


@pytest.mark.django_db
def test_dashboard_counts(client, company):
    JobApplication.objects.create(company=company, job_title="PM", status="applied")
    JobApplication.objects.create(company=company, job_title="PM 2", status="offer")
    JobApplication.objects.create(company=company, job_title="PM 3", status="rejected")

    response = client.get(reverse("applications:dashboard"))
    assert response.context["total"] == 3
    assert response.context["offers"] == 1
    assert response.context["rejected"] == 1


@pytest.mark.django_db
def test_export_xlsx(client, company):
    JobApplication.objects.create(
        company=company, job_title="AI Product Manager", applied_date=date(2026, 9, 1)
    )
    response = client.get(reverse("applications:export_xlsx"))
    assert response.status_code == 200

    ws = load_workbook(BytesIO(response.content)).active
    assert ws["A1"].value == "Company"
    assert ws["A2"].value == "Tencent"