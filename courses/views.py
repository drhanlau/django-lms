from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from django.utils.text import slugify
from django.http import HttpResponseForbidden
from .models import Course, Lesson, Enrollment, LessonProgress, Category
from .forms import CourseForm, LessonForm


def course_list(request):
    """List all published courses."""
    courses = Course.objects.filter(status=Course.Status.PUBLISHED)

    # Search functionality
    query = request.GET.get('q')
    if query:
        courses = courses.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query)
        )

    # Category filter
    category_slug = request.GET.get('category')
    if category_slug:
        courses = courses.filter(category__slug=category_slug)

    # Level filter
    level = request.GET.get('level')
    if level:
        courses = courses.filter(level=level)

    categories = Category.objects.all()

    context = {
        'courses': courses,
        'categories': categories,
        'query': query,
        'selected_category': category_slug,
        'selected_level': level,
    }
    return render(request, 'courses/course_list.html', context)


def course_detail(request, slug):
    """Display course details."""
    course = get_object_or_404(Course, slug=slug)
    lessons = course.lessons.all()

    is_enrolled = False
    enrollment = None
    if request.user.is_authenticated:
        enrollment = Enrollment.objects.filter(
            student=request.user,
            course=course
        ).first()
        is_enrolled = enrollment is not None

    context = {
        'course': course,
        'lessons': lessons,
        'is_enrolled': is_enrolled,
        'enrollment': enrollment,
    }
    return render(request, 'courses/course_detail.html', context)


@login_required
def enroll_course(request, slug):
    """Enroll a student in a course."""
    course = get_object_or_404(Course, slug=slug, status=Course.Status.PUBLISHED)

    if not request.user.is_student:
        messages.error(request, 'Only students can enroll in courses.')
        return redirect('course_detail', slug=slug)

    enrollment, created = Enrollment.objects.get_or_create(
        student=request.user,
        course=course
    )

    if created:
        messages.success(request, f'Successfully enrolled in {course.title}!')
    else:
        messages.info(request, 'You are already enrolled in this course.')

    return redirect('course_detail', slug=slug)


@login_required
def lesson_detail(request, course_slug, lesson_slug):
    """Display lesson content."""
    course = get_object_or_404(Course, slug=course_slug)
    lesson = get_object_or_404(Lesson, course=course, slug=lesson_slug)

    # Check if user is enrolled or is the instructor
    enrollment = None
    if request.user != course.instructor:
        enrollment = get_object_or_404(
            Enrollment,
            student=request.user,
            course=course
        )

        # Update or create lesson progress
        progress, _ = LessonProgress.objects.get_or_create(
            enrollment=enrollment,
            lesson=lesson
        )

    # Get previous and next lessons
    lessons = list(course.lessons.all())
    current_index = next(
        (i for i, l in enumerate(lessons) if l.id == lesson.id),
        0
    )
    prev_lesson = lessons[current_index - 1] if current_index > 0 else None
    next_lesson = lessons[current_index + 1] if current_index < len(lessons) - 1 else None

    context = {
        'course': course,
        'lesson': lesson,
        'enrollment': enrollment,
        'prev_lesson': prev_lesson,
        'next_lesson': next_lesson,
    }
    return render(request, 'courses/lesson_detail.html', context)


@login_required
def complete_lesson(request, course_slug, lesson_slug):
    """Mark a lesson as completed."""
    course = get_object_or_404(Course, slug=course_slug)
    lesson = get_object_or_404(Lesson, course=course, slug=lesson_slug)
    enrollment = get_object_or_404(
        Enrollment,
        student=request.user,
        course=course
    )

    progress, _ = LessonProgress.objects.get_or_create(
        enrollment=enrollment,
        lesson=lesson
    )
    progress.is_completed = True
    progress.completed_at = timezone.now()
    progress.save()

    # Check if all lessons are completed
    total_lessons = course.lessons.count()
    completed_lessons = enrollment.lesson_progress.filter(is_completed=True).count()

    if total_lessons == completed_lessons:
        enrollment.is_completed = True
        enrollment.completed_at = timezone.now()
        enrollment.save()
        messages.success(request, f'Congratulations! You have completed {course.title}!')

    # Redirect to next lesson if available
    lessons = list(course.lessons.all())
    current_index = next(
        (i for i, l in enumerate(lessons) if l.id == lesson.id),
        0
    )
    if current_index < len(lessons) - 1:
        next_lesson = lessons[current_index + 1]
        return redirect('lesson_detail', course_slug=course.slug, lesson_slug=next_lesson.slug)

    return redirect('course_detail', slug=course.slug)


# Instructor views

@login_required
def instructor_courses(request):
    """List courses for instructor."""
    if not request.user.is_instructor:
        return HttpResponseForbidden("Only instructors can access this page.")

    courses = Course.objects.filter(instructor=request.user)
    return render(request, 'courses/instructor_courses.html', {'courses': courses})


@login_required
def create_course(request):
    """Create a new course."""
    if not request.user.is_instructor:
        return HttpResponseForbidden("Only instructors can create courses.")

    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES)
        if form.is_valid():
            course = form.save(commit=False)
            course.instructor = request.user
            if not course.slug:
                course.slug = slugify(course.title)
            course.save()
            messages.success(request, 'Course created successfully!')
            return redirect('instructor_courses')
    else:
        form = CourseForm()

    return render(request, 'courses/course_form.html', {'form': form, 'action': 'Create'})


@login_required
def edit_course(request, slug):
    """Edit an existing course."""
    course = get_object_or_404(Course, slug=slug, instructor=request.user)

    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES, instance=course)
        if form.is_valid():
            form.save()
            messages.success(request, 'Course updated successfully!')
            return redirect('instructor_courses')
    else:
        form = CourseForm(instance=course)

    return render(request, 'courses/course_form.html', {
        'form': form,
        'course': course,
        'action': 'Edit'
    })


@login_required
def delete_course(request, slug):
    """Delete a course."""
    course = get_object_or_404(Course, slug=slug, instructor=request.user)

    if request.method == 'POST':
        course.delete()
        messages.success(request, 'Course deleted successfully!')
        return redirect('instructor_courses')

    return render(request, 'courses/course_confirm_delete.html', {'course': course})


@login_required
def manage_lessons(request, course_slug):
    """Manage lessons for a course."""
    course = get_object_or_404(Course, slug=course_slug, instructor=request.user)
    lessons = course.lessons.all()

    return render(request, 'courses/manage_lessons.html', {
        'course': course,
        'lessons': lessons
    })


@login_required
def create_lesson(request, course_slug):
    """Create a new lesson."""
    course = get_object_or_404(Course, slug=course_slug, instructor=request.user)

    if request.method == 'POST':
        form = LessonForm(request.POST, request.FILES)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.course = course
            if not lesson.slug:
                lesson.slug = slugify(lesson.title)
            lesson.save()
            messages.success(request, 'Lesson created successfully!')
            return redirect('manage_lessons', course_slug=course.slug)
    else:
        # Set default order to be last
        initial_order = course.lessons.count() + 1
        form = LessonForm(initial={'order': initial_order})

    return render(request, 'courses/lesson_form.html', {
        'form': form,
        'course': course,
        'action': 'Create'
    })


@login_required
def edit_lesson(request, course_slug, lesson_slug):
    """Edit an existing lesson."""
    course = get_object_or_404(Course, slug=course_slug, instructor=request.user)
    lesson = get_object_or_404(Lesson, course=course, slug=lesson_slug)

    if request.method == 'POST':
        form = LessonForm(request.POST, request.FILES, instance=lesson)
        if form.is_valid():
            form.save()
            messages.success(request, 'Lesson updated successfully!')
            return redirect('manage_lessons', course_slug=course.slug)
    else:
        form = LessonForm(instance=lesson)

    return render(request, 'courses/lesson_form.html', {
        'form': form,
        'course': course,
        'lesson': lesson,
        'action': 'Edit'
    })


@login_required
def delete_lesson(request, course_slug, lesson_slug):
    """Delete a lesson."""
    course = get_object_or_404(Course, slug=course_slug, instructor=request.user)
    lesson = get_object_or_404(Lesson, course=course, slug=lesson_slug)

    if request.method == 'POST':
        lesson.delete()
        messages.success(request, 'Lesson deleted successfully!')
        return redirect('manage_lessons', course_slug=course.slug)

    return render(request, 'courses/lesson_confirm_delete.html', {
        'course': course,
        'lesson': lesson
    })
