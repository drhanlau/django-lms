# Django Learning Management System (LMS)

A full-featured Learning Management System built with Django, featuring course management, student enrollment, progress tracking, and quiz assessments.

## Features

### User Management
- **Role-based access control**: Admin, Instructor, and Student roles
- **User registration and authentication**
- **Profile management** with profile pictures

### Course Management
- **Course creation and editing** for instructors
- **Course categories and levels** (Beginner, Intermediate, Advanced)
- **Course thumbnails** and descriptions
- **Draft/Published/Archived** status management

### Lessons
- **Multiple content types**: Video, Text, PDF
- **Lesson ordering** and duration tracking
- **Preview lessons** for non-enrolled users
- **File attachments** for downloadable resources

### Enrollment & Progress
- **Student enrollment** in courses
- **Lesson completion tracking**
- **Progress percentage** calculation
- **Course completion** certificates

### Quizzes & Assessments
- **Multiple question types**: Multiple Choice, True/False, Short Answer
- **Configurable passing scores**
- **Time limits** for quizzes
- **Attempt limits** per student
- **Detailed results** with explanations

## Installation

### Prerequisites
- Python 3.10+
- pip

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd django-lms
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**
   ```bash
   python manage.py migrate
   ```

5. **Create a superuser**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Main site: http://127.0.0.1:8000/
   - Admin panel: http://127.0.0.1:8000/admin/

## Project Structure

```
django-lms/
├── accounts/           # User management app
│   ├── models.py      # Custom User model
│   ├── views.py       # Auth views
│   └── forms.py       # Registration forms
├── courses/           # Course management app
│   ├── models.py      # Course, Lesson, Enrollment models
│   ├── views.py       # Course and lesson views
│   └── forms.py       # Course forms
├── quizzes/           # Quiz and assessment app
│   ├── models.py      # Quiz, Question, Answer models
│   ├── views.py       # Quiz views
│   └── forms.py       # Quiz forms
├── templates/         # HTML templates
│   ├── base.html      # Base template
│   ├── accounts/      # Account templates
│   ├── courses/       # Course templates
│   └── quizzes/       # Quiz templates
├── static/            # Static files (CSS, JS)
├── media/             # User uploaded files
├── lms_project/       # Project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── manage.py
├── requirements.txt
└── README.md
```

## Usage

### For Students
1. Register for an account (select "Student" role)
2. Browse available courses
3. Enroll in courses
4. Complete lessons and track progress
5. Take quizzes to test knowledge

### For Instructors
1. Register for an account (select "Instructor" role)
2. Create new courses from the dashboard
3. Add lessons with various content types
4. Create quizzes with questions
5. Monitor student enrollment and progress

### For Admins
1. Access the admin panel at `/admin/`
2. Manage all users, courses, and content
3. Create categories
4. View all enrollments and quiz attempts

## Configuration

### Environment Variables
Create a `.env` file for production settings:

```env
DJANGO_SECRET_KEY=your-secret-key-here
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
```

### Database
By default, SQLite is used. For production, configure PostgreSQL or MySQL in `settings.py`.

## License

This project is open source and available under the MIT License.
