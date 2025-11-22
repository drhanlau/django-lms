from django import forms
from .models import Quiz, Question, Choice


class QuizForm(forms.ModelForm):
    """Form for creating and editing quizzes."""

    class Meta:
        model = Quiz
        fields = ['title', 'description', 'lesson', 'passing_score',
                  'time_limit_minutes', 'max_attempts', 'is_active']

    def __init__(self, *args, course=None, **kwargs):
        super().__init__(*args, **kwargs)
        if course:
            self.fields['lesson'].queryset = course.lessons.all()
            self.fields['lesson'].required = False


class QuestionForm(forms.ModelForm):
    """Form for creating and editing questions."""

    class Meta:
        model = Question
        fields = ['question_type', 'text', 'marks', 'order', 'explanation']
        widgets = {
            'text': forms.Textarea(attrs={'rows': 3}),
            'explanation': forms.Textarea(attrs={'rows': 2}),
        }


class ChoiceForm(forms.ModelForm):
    """Form for creating and editing choices."""

    class Meta:
        model = Choice
        fields = ['text', 'is_correct']


ChoiceFormSet = forms.inlineformset_factory(
    Question,
    Choice,
    form=ChoiceForm,
    extra=4,
    max_num=6,
    can_delete=True
)


class QuizAnswerForm(forms.Form):
    """Dynamic form for answering quiz questions."""

    def __init__(self, *args, question=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.question = question

        if question:
            if question.question_type in ['multiple_choice', 'true_false']:
                choices = [(c.id, c.text) for c in question.choices.all()]
                self.fields['answer'] = forms.ChoiceField(
                    choices=choices,
                    widget=forms.RadioSelect,
                    label=question.text
                )
            else:
                self.fields['answer'] = forms.CharField(
                    widget=forms.Textarea(attrs={'rows': 3}),
                    label=question.text
                )
