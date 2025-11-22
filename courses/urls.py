from django.urls import path
from . import views

urlpatterns = [
    # Public course views
    path('', views.course_list, name='course_list'),
    path('course/<slug:slug>/', views.course_detail, name='course_detail'),
    path('course/<slug:slug>/enroll/', views.enroll_course, name='enroll_course'),

    # Lesson views
    path('course/<slug:course_slug>/lesson/<slug:lesson_slug>/',
         views.lesson_detail, name='lesson_detail'),
    path('course/<slug:course_slug>/lesson/<slug:lesson_slug>/complete/',
         views.complete_lesson, name='complete_lesson'),

    # Instructor views
    path('instructor/', views.instructor_courses, name='instructor_courses'),
    path('instructor/create/', views.create_course, name='create_course'),
    path('instructor/edit/<slug:slug>/', views.edit_course, name='edit_course'),
    path('instructor/delete/<slug:slug>/', views.delete_course, name='delete_course'),

    # Lesson management
    path('instructor/<slug:course_slug>/lessons/',
         views.manage_lessons, name='manage_lessons'),
    path('instructor/<slug:course_slug>/lessons/create/',
         views.create_lesson, name='create_lesson'),
    path('instructor/<slug:course_slug>/lessons/edit/<slug:lesson_slug>/',
         views.edit_lesson, name='edit_lesson'),
    path('instructor/<slug:course_slug>/lessons/delete/<slug:lesson_slug>/',
         views.delete_lesson, name='delete_lesson'),
]
