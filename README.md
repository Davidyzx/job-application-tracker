# Job Application Tracker

I applied to a lot of jobs this year and tracked part of them in a spreadsheet. It worked, but it was hard to see the big picture without scrolling back and forth. This is a small Django app I built to replace it.

## Features

- Add and edit applications through a simple form
- List all applications and filter by status
- Dashboard with application counts by status and by week (Chart.js)
- Export everything to an .xlsx file
- Manage companies and applications in Django Admin
- Runs in Docker

## Data model
![Entity Relationship Diagram](erd.png)
- **Company**: name, city, website
- **JobApplication**: company (foreign key), job title, applied date, status, notes

One company can have many applications.

Status options: Applied, Online Assessment, Interviewing, Offer, Rejected, Withdrawn.

## Run with Docker

```
docker build -t job-application-tracker .
docker run --rm --name job-tracker -p 8000:8000 -v ${PWD}/data:/app/data job-application-tracker
```

Then open http://127.0.0.1:8000.

The SQLite database is stored in `data/`, which is mounted as a volume so the data stays after the container stops.

To create an admin account:

```
docker exec -it job-tracker python manage.py createsuperuser
```

## Run locally

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Tests

```
docker exec job-tracker python -m pytest -v
```

Or `pytest -v` locally. The tests cover creating an application, the dashboard counts, and the xlsx export.

## Project structure

```
applications/
    models.py       Company and JobApplication
    views.py        dashboard, list, create/edit, export
    forms.py        JobApplicationForm
    admin.py        admin config
    tests.py
    templates/applications/
config/             settings and root urls
Dockerfile
requirements.txt
```
