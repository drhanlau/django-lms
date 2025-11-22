from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from django.utils import timezone
from .models import Quiz, Question, Choice, QuizAttempt, Answer
from .forms import QuizForm, QuestionForm, ChoiceFormSet
from courses.models import Course, Enrollment


@login_required
def quiz_detail(request, quiz_id):
    """Display quiz details and start option."""
    quiz = get_object_or_404(Quiz, id=quiz_id, is_active=True)
    course = quiz.course

    # Check enrollment
    if request.user.is_student:
        enrollment = get_object_or_404(
            Enrollment,
            student=request.user,
            course=course
        )

    # Get previous attempts
    attempts = QuizAttempt.objects.filter(
        student=request.user,
        quiz=quiz
    )

    # Check if can attempt
    can_attempt = True
    if quiz.max_attempts > 0 and attempts.count() >= quiz.max_attempts:
        can_attempt = False

    context = {
        'quiz': quiz,
        'course': course,
        'attempts': attempts,
        'can_attempt': can_attempt,
    }
    return render(request, 'quizzes/quiz_detail.html', context)


@login_required
def take_quiz(request, quiz_id):
    """Take a quiz."""
    quiz = get_object_or_404(Quiz, id=quiz_id, is_active=True)
    course = quiz.course

    # Check enrollment
    if request.user.is_student:
        get_object_or_404(Enrollment, student=request.user, course=course)

    # Check attempt limits
    attempts_count = QuizAttempt.objects.filter(
        student=request.user,
        quiz=quiz
    ).count()

    if quiz.max_attempts > 0 and attempts_count >= quiz.max_attempts:
        messages.error(request, 'You have reached the maximum number of attempts.')
        return redirect('quiz_detail', quiz_id=quiz.id)

    # Create or get current attempt
    attempt = QuizAttempt.objects.filter(
        student=request.user,
        quiz=quiz,
        completed_at__isnull=True
    ).first()

    if not attempt:
        attempt = QuizAttempt.objects.create(
            student=request.user,
            quiz=quiz
        )

    questions = quiz.questions.all()

    if request.method == 'POST':
        # Process answers
        for question in questions:
            answer_key = f'question_{question.id}'
            answer_value = request.POST.get(answer_key)

            if answer_value:
                answer, _ = Answer.objects.get_or_create(
                    attempt=attempt,
                    question=question
                )

                if question.question_type in ['multiple_choice', 'true_false']:
                    try:
                        choice = Choice.objects.get(id=int(answer_value))
                        answer.selected_choice = choice
                    except (ValueError, Choice.DoesNotExist):
                        pass
                else:
                    answer.text_answer = answer_value

                answer.check_answer()
                answer.save()

        # Complete the attempt
        attempt.completed_at = timezone.now()
        attempt.calculate_score()
        attempt.save()

        messages.success(request, f'Quiz completed! Your score: {attempt.score:.1f}%')
        return redirect('quiz_results', attempt_id=attempt.id)

    context = {
        'quiz': quiz,
        'questions': questions,
        'attempt': attempt,
    }
    return render(request, 'quizzes/take_quiz.html', context)


@login_required
def quiz_results(request, attempt_id):
    """Display quiz results."""
    attempt = get_object_or_404(
        QuizAttempt,
        id=attempt_id,
        student=request.user
    )

    answers = attempt.answers.select_related('question', 'selected_choice')

    context = {
        'attempt': attempt,
        'answers': answers,
    }
    return render(request, 'quizzes/quiz_results.html', context)


# Instructor views

@login_required
def manage_quizzes(request, course_slug):
    """Manage quizzes for a course."""
    course = get_object_or_404(Course, slug=course_slug, instructor=request.user)
    quizzes = Quiz.objects.filter(course=course)

    return render(request, 'quizzes/manage_quizzes.html', {
        'course': course,
        'quizzes': quizzes
    })


@login_required
def create_quiz(request, course_slug):
    """Create a new quiz."""
    course = get_object_or_404(Course, slug=course_slug, instructor=request.user)

    if request.method == 'POST':
        form = QuizForm(request.POST, course=course)
        if form.is_valid():
            quiz = form.save(commit=False)
            quiz.course = course
            quiz.save()
            messages.success(request, 'Quiz created successfully!')
            return redirect('manage_questions', quiz_id=quiz.id)
    else:
        form = QuizForm(course=course)

    return render(request, 'quizzes/quiz_form.html', {
        'form': form,
        'course': course,
        'action': 'Create'
    })


@login_required
def edit_quiz(request, quiz_id):
    """Edit an existing quiz."""
    quiz = get_object_or_404(Quiz, id=quiz_id, course__instructor=request.user)
    course = quiz.course

    if request.method == 'POST':
        form = QuizForm(request.POST, instance=quiz, course=course)
        if form.is_valid():
            form.save()
            messages.success(request, 'Quiz updated successfully!')
            return redirect('manage_quizzes', course_slug=course.slug)
    else:
        form = QuizForm(instance=quiz, course=course)

    return render(request, 'quizzes/quiz_form.html', {
        'form': form,
        'quiz': quiz,
        'course': course,
        'action': 'Edit'
    })


@login_required
def delete_quiz(request, quiz_id):
    """Delete a quiz."""
    quiz = get_object_or_404(Quiz, id=quiz_id, course__instructor=request.user)
    course = quiz.course

    if request.method == 'POST':
        quiz.delete()
        messages.success(request, 'Quiz deleted successfully!')
        return redirect('manage_quizzes', course_slug=course.slug)

    return render(request, 'quizzes/quiz_confirm_delete.html', {'quiz': quiz})


@login_required
def manage_questions(request, quiz_id):
    """Manage questions for a quiz."""
    quiz = get_object_or_404(Quiz, id=quiz_id, course__instructor=request.user)
    questions = quiz.questions.all()

    return render(request, 'quizzes/manage_questions.html', {
        'quiz': quiz,
        'questions': questions
    })


@login_required
def create_question(request, quiz_id):
    """Create a new question."""
    quiz = get_object_or_404(Quiz, id=quiz_id, course__instructor=request.user)

    if request.method == 'POST':
        form = QuestionForm(request.POST)
        formset = ChoiceFormSet(request.POST)

        if form.is_valid():
            question = form.save(commit=False)
            question.quiz = quiz
            question.save()

            formset = ChoiceFormSet(request.POST, instance=question)
            if formset.is_valid():
                formset.save()
                messages.success(request, 'Question created successfully!')
                return redirect('manage_questions', quiz_id=quiz.id)
    else:
        initial_order = quiz.questions.count() + 1
        form = QuestionForm(initial={'order': initial_order})
        formset = ChoiceFormSet()

    return render(request, 'quizzes/question_form.html', {
        'form': form,
        'formset': formset,
        'quiz': quiz,
        'action': 'Create'
    })


@login_required
def edit_question(request, question_id):
    """Edit an existing question."""
    question = get_object_or_404(
        Question,
        id=question_id,
        quiz__course__instructor=request.user
    )
    quiz = question.quiz

    if request.method == 'POST':
        form = QuestionForm(request.POST, instance=question)
        formset = ChoiceFormSet(request.POST, instance=question)

        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            messages.success(request, 'Question updated successfully!')
            return redirect('manage_questions', quiz_id=quiz.id)
    else:
        form = QuestionForm(instance=question)
        formset = ChoiceFormSet(instance=question)

    return render(request, 'quizzes/question_form.html', {
        'form': form,
        'formset': formset,
        'quiz': quiz,
        'question': question,
        'action': 'Edit'
    })


@login_required
def delete_question(request, question_id):
    """Delete a question."""
    question = get_object_or_404(
        Question,
        id=question_id,
        quiz__course__instructor=request.user
    )
    quiz = question.quiz

    if request.method == 'POST':
        question.delete()
        messages.success(request, 'Question deleted successfully!')
        return redirect('manage_questions', quiz_id=quiz.id)

    return render(request, 'quizzes/question_confirm_delete.html', {
        'question': question,
        'quiz': quiz
    })
