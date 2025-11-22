from django.urls import path
from . import views

urlpatterns = [
    # Student quiz views
    path('<int:quiz_id>/', views.quiz_detail, name='quiz_detail'),
    path('<int:quiz_id>/take/', views.take_quiz, name='take_quiz'),
    path('results/<int:attempt_id>/', views.quiz_results, name='quiz_results'),

    # Instructor quiz management
    path('manage/<slug:course_slug>/', views.manage_quizzes, name='manage_quizzes'),
    path('create/<slug:course_slug>/', views.create_quiz, name='create_quiz'),
    path('edit/<int:quiz_id>/', views.edit_quiz, name='edit_quiz'),
    path('delete/<int:quiz_id>/', views.delete_quiz, name='delete_quiz'),

    # Question management
    path('<int:quiz_id>/questions/', views.manage_questions, name='manage_questions'),
    path('<int:quiz_id>/questions/create/', views.create_question, name='create_question'),
    path('questions/edit/<int:question_id>/', views.edit_question, name='edit_question'),
    path('questions/delete/<int:question_id>/', views.delete_question, name='delete_question'),
]
