from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import TemplateView
from .forms import CustomUserCreationForm, ProfileUpdateForm


def home(request):
    """Home page view."""
    return render(request, 'home.html')


def register(request):
    """User registration view."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()

    return render(request, 'accounts/register.html', {'form': form})


@login_required
def dashboard(request):
    """User dashboard view."""
    user = request.user
    context = {
        'user': user,
    }

    if user.is_student:
        # Get enrolled courses and progress
        from courses.models import Enrollment
        enrollments = Enrollment.objects.filter(student=user).select_related('course')
        context['enrollments'] = enrollments

    elif user.is_instructor:
        # Get courses taught by instructor
        from courses.models import Course
        courses = Course.objects.filter(instructor=user)
        context['courses'] = courses

    return render(request, 'accounts/dashboard.html', context)


@login_required
def profile(request):
    """User profile view."""
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = ProfileUpdateForm(instance=request.user)

    return render(request, 'accounts/profile.html', {'form': form})
