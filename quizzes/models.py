from django.db import models
from django.conf import settings
from courses.models import Course, Lesson


class Quiz(models.Model):
    """Quiz model for course assessments."""

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='quizzes'
    )
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name='quizzes',
        null=True,
        blank=True
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    passing_score = models.PositiveIntegerField(default=70)
    time_limit_minutes = models.PositiveIntegerField(
        default=0,
        help_text='0 means no time limit'
    )
    max_attempts = models.PositiveIntegerField(
        default=0,
        help_text='0 means unlimited attempts'
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'quizzes'
        ordering = ['course', 'created_at']

    def __str__(self):
        return f"{self.course.title} - {self.title}"

    @property
    def total_questions(self):
        return self.questions.count()

    @property
    def total_marks(self):
        return sum(q.marks for q in self.questions.all())


class Question(models.Model):
    """Question model for quizzes."""

    class QuestionType(models.TextChoices):
        MULTIPLE_CHOICE = 'multiple_choice', 'Multiple Choice'
        TRUE_FALSE = 'true_false', 'True/False'
        SHORT_ANSWER = 'short_answer', 'Short Answer'

    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE,
        related_name='questions'
    )
    question_type = models.CharField(
        max_length=20,
        choices=QuestionType.choices,
        default=QuestionType.MULTIPLE_CHOICE
    )
    text = models.TextField()
    marks = models.PositiveIntegerField(default=1)
    order = models.PositiveIntegerField(default=0)
    explanation = models.TextField(
        blank=True,
        help_text='Explanation shown after answering'
    )

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"Q{self.order}: {self.text[:50]}..."


class Choice(models.Model):
    """Choice model for multiple choice questions."""

    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='choices'
    )
    text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.text} ({'Correct' if self.is_correct else 'Incorrect'})"


class QuizAttempt(models.Model):
    """Track student quiz attempts."""

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='quiz_attempts'
    )
    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE,
        related_name='attempts'
    )
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True
    )
    is_passed = models.BooleanField(default=False)

    class Meta:
        ordering = ['-started_at']

    def __str__(self):
        return f"{self.student.username} - {self.quiz.title} ({self.score}%)"

    @property
    def is_completed(self):
        return self.completed_at is not None

    def calculate_score(self):
        """Calculate the score for this attempt."""
        total_marks = self.quiz.total_marks
        if total_marks == 0:
            return 0

        earned_marks = sum(
            answer.question.marks
            for answer in self.answers.all()
            if answer.is_correct
        )
        self.score = (earned_marks / total_marks) * 100
        self.is_passed = self.score >= self.quiz.passing_score
        return self.score


class Answer(models.Model):
    """Store student answers for quiz attempts."""

    attempt = models.ForeignKey(
        QuizAttempt,
        on_delete=models.CASCADE,
        related_name='answers'
    )
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='answers'
    )
    selected_choice = models.ForeignKey(
        Choice,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    text_answer = models.TextField(blank=True)
    is_correct = models.BooleanField(default=False)

    class Meta:
        unique_together = ['attempt', 'question']

    def __str__(self):
        return f"Answer for {self.question}"

    def check_answer(self):
        """Check if the answer is correct."""
        if self.question.question_type == Question.QuestionType.MULTIPLE_CHOICE:
            if self.selected_choice:
                self.is_correct = self.selected_choice.is_correct
        elif self.question.question_type == Question.QuestionType.TRUE_FALSE:
            if self.selected_choice:
                self.is_correct = self.selected_choice.is_correct
        # Short answer requires manual grading
        return self.is_correct
