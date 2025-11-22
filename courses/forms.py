from django import forms
from .models import Course, Lesson, Category


class CourseForm(forms.ModelForm):
    """Form for creating and updating courses."""

    class Meta:
        model = Course
        fields = [
            'title', 'slug', 'description', 'category', 'thumbnail',
            'status', 'level', 'price', 'is_free'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['slug'].help_text = 'URL-friendly version of title (auto-generated if left blank)'


class LessonForm(forms.ModelForm):
    """Form for creating and updating lessons."""

    class Meta:
        model = Lesson
        fields = [
            'title', 'slug', 'content_type', 'content',
            'video_url', 'file', 'order', 'duration_minutes', 'is_preview'
        ]
        widgets = {
            'content': forms.Textarea(attrs={'rows': 10}),
        }


class CategoryForm(forms.ModelForm):
    """Form for creating categories."""

    class Meta:
        model = Category
        fields = ['name', 'slug', 'description']
