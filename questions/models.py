from django.db import models
from users.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

from courses.models import SubModule


class QuestionType(models.TextChoices):
    PREV_EXAM = 'PE', 'Prev Exam'
    TRAINING = 'T', 'Training'


class Question(models.Model):
    sub_module = models.ForeignKey(SubModule, on_delete=models.CASCADE, related_name='questions')

    # Question content
    title = models.TextField()
    content = models.TextField(blank=True)
    image = models.ImageField(upload_to='questions/images/', blank=True, null=True)

    question_type = models.CharField(max_length=2, choices=QuestionType.choices, default=QuestionType.PREV_EXAM)

    question_year = models.CharField(max_length=30, blank=True, null=True)

    # Metadata
    difficulty = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    points = models.PositiveIntegerField(default=1)
    time_limit_seconds = models.PositiveIntegerField(default=60, help_text="Time limit in seconds")
    is_active = models.BooleanField(default=True)

    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    tags = models.JSONField(default=list, blank=True)

    class Meta:
        ordering = ['sub_module', 'difficulty', 'created_at']
        indexes = [
            models.Index(fields=['sub_module', 'is_active']),
            models.Index(fields=['difficulty']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.id} - {self.title[:100]}..."


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    text = models.TextField()
    image = models.ImageField(upload_to='choices/images/', blank=True, null=True)
    is_correct = models.BooleanField(default=False)
    explanation = models.TextField(blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['question', 'display_order']
        unique_together = ['question', 'text']

    def __str__(self):
        return f"{self.text[:50]}..."


class QuestionExplanation(models.Model):
    question = models.OneToOneField(Question, on_delete=models.CASCADE, related_name='explanation')
    text = models.TextField()
    image = models.ImageField(upload_to='explanations/images/', blank=True, null=True)
    video_url = models.URLField(blank=True)
    references = models.TextField(blank=True)

    def __str__(self):
        return f"Explanation for {self.question.title[:50]}..."
