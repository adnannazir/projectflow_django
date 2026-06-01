# ProjectFlow — Django Project Management App

A full-stack Django project management application using Windmill Dashboard (Tailwind CSS + Alpine.js).

## Features
- **Dashboard** with stats cards and Chart.js task overview
- **Project management** — create, edit, delete with status/priority filtering
- **Kanban board** per project (To Do → In Progress → Review → Done)
- **Task management** — assign tasks, set due dates, track priority
- **Comments** on tasks
- **Dark mode** toggle with localStorage persistence
- **User authentication** — login, register, profile
- **Mobile-responsive** sidebar

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run migrations
python manage.py migrate

# 3. Create a superuser (or use demo data)
python manage.py createsuperuser

# 4. Start the server
python manage.py runserver
```

Then visit http://127.0.0.1:8000

## Demo Credentials (if you used the demo script)
- `admin` / `admin123`
- `alice` / `alice123`
- `bob` / `bob123`

## Tech Stack
- Django 4.2+
- Tailwind CSS (CDN)
- Alpine.js (CDN)
- Chart.js (CDN)
- Font Awesome 6 (CDN)
- SQLite (default, swap for PostgreSQL in production)

## Project Structure
```
project_manager/     # Django settings & root URLs
projects/            # Core app: models, views, forms, URLs, template tags
accounts/            # Auth app: register, login, profile
templates/           # All HTML templates (Windmill-style layout)
```
## Screenshots

### Dashboard / Project List

![Project List](screenshots/project-list.png)

### Add Project

![Add Project](screenshots/project-add.png)

### Edit Project

![Edit Project](screenshots/project-edit.png)

### Project Details

![Project Details](screenshots/project-detail.png)

### Task List

![Task List](screenshots/task-list.png)

### Add Task

![Add Task](screenshots/task-add.png)


### User Profile

![User Profile](screenshots/profile.png)

### Profile Update

![Profile Update](screenshots/profile-edit.png)

### Application Overview

![Overview](screenshots/overview.png)

## Future Improvements

* Project deadlines and reminders
* Team collaboration features
* Email notifications
* File attachments
* Project analytics dashboard
* REST API support

## Author

Adnan
Software Developer | Django Enthusiast
