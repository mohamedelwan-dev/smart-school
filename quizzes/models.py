from django.db import models
from courses.models import Grade, Module, SubModule
from questions.models import Question, Choice
from users.models import User


class QuizType(models.TextChoices):
    MODULE_PRACTICE = 'MP', 'Module Practice'
    SUB_MODULE_PRACTICE = 'SP', 'Sub-module Practice'
    RANDOM_POOL = 'RP', 'Random Pool'
    TIMED_EXAM = 'TE', 'Timed Exam'
    MOCK_TEST = 'MT', 'Mock Test'


class Quiz(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    quiz_type = models.CharField(max_length=2, choices=QuizType.choices, default=QuizType.MODULE_PRACTICE)

    # scope of the quiz
    grade = models.ForeignKey(Grade, on_delete=models.CASCADE, null=True, blank=True, related_name='quizzes')
    module = models.ForeignKey(Module, on_delete=models.CASCADE, null=True, blank=True, related_name='quizzes')
    sub_module = models.ForeignKey(SubModule, on_delete=models.CASCADE, null=True, blank=True, related_name='quizzes')

    # Configuration
    question_count = models.PositiveIntegerField(default=10)
    time_limit_minutes = models.PositiveIntegerField(default=30)
    passing_score = models.PositiveIntegerField(default=70, help_text="Passing percentage")
    show_explanations = models.BooleanField(default=True)
    allow_retake = models.BooleanField(default=True)

    # Questions selection
    questions = models.ManyToManyField(Question, through='QuizQuestion')

    # Metadata
    is_active = models.BooleanField(default=True)
    is_public = models.BooleanField(default=True)

    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='created_quizzes')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Quizzes'

    def __str__(self):
        return self.title


class QuizQuestion(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    display_order = models.PositiveIntegerField(default=0)
    points = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ['quiz', 'display_order']
        unique_together = ['quiz', 'question']
        indexes = [
            models.Index(fields=['quiz', 'display_order']),
        ]


class UserQuizAttempt(models.Model):
    """Tracks user's quiz attempts"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='quiz_attempts')
    quiz = models.ForeignKey(Quiz, on_delete=models.SET_NULL, related_name='attempts', null=True)

    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    score = models.FloatField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)
    time_spent_seconds = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-started_at']
        unique_together = ['user', 'quiz', 'started_at']

    def __str__(self):
        return f"{self.user.username} - {self.quiz.title} - {self.started_at}"


class UserQuestionResponse(models.Model):
    attempt = models.ForeignKey(UserQuizAttempt, on_delete=models.CASCADE, related_name='question_responses')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_choices = models.ManyToManyField(Choice)
    is_correct = models.BooleanField()
    time_spent_seconds = models.PositiveIntegerField(default=0)
    answered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['answered_at']

    def __str__(self):
        return f"{self.attempt.user.username} - Q{self.question.id}"


class UserProgress(models.Model):
    """Tracks user progress through modules and submodules"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='progress')
    sub_module = models.ForeignKey(SubModule, on_delete=models.CASCADE, related_name='user_progress')

    # Progress metrics
    questions_attempted = models.PositiveIntegerField(default=0)
    questions_correct = models.PositiveIntegerField(default=0)
    accuracy = models.FloatField(default=0.0)
    time_spent_seconds = models.PositiveIntegerField(default=0)
    last_attempted = models.DateTimeField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)

    class Meta:
        unique_together = ['user', 'sub_module']
        verbose_name_plural = 'User Progress'

    def __str__(self):
        return f"{self.user.username} - {self.sub_module}"
