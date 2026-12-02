from django.contrib import admin
from .models import (
    Quiz,
    QuizQuestion,
    UserQuizAttempt,
    UserQuestionResponse,
    UserProgress,
)


class QuizQuestionInline(admin.TabularInline):
    model = QuizQuestion
    extra = 1
    ordering = ("display_order",)
    autocomplete_fields = ("question",)


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "quiz_type",
        "grade",
        "module",
        "sub_module",
        "question_count",
        "time_limit_minutes",
        "is_active",
        "created_at",
    )
    list_filter = (
        "quiz_type",
        "is_active",
        "is_public",
        "grade",
        "module",
        "sub_module",
    )
    search_fields = ("title", "description")
    ordering = ("-created_at",)
    autocomplete_fields = (
        "grade",
        "module",
        "sub_module",
        "created_by",
    )
    readonly_fields = ("created_at", "updated_at")
    inlines = [QuizQuestionInline]


@admin.register(QuizQuestion)
class QuizQuestionAdmin(admin.ModelAdmin):
    list_display = ("quiz", "question", "display_order", "points")
    list_filter = ("quiz",)
    ordering = ("quiz", "display_order")
    autocomplete_fields = ("quiz", "question")


class UserQuestionResponseInline(admin.TabularInline):
    model = UserQuestionResponse
    extra = 0
    autocomplete_fields = ("question", "selected_choices")


@admin.register(UserQuizAttempt)
class UserQuizAttemptAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "quiz",
        "score",
        "is_completed",
        "started_at",
        "completed_at",
    )
    list_filter = ("is_completed", "quiz")
    search_fields = ("user__username", "quiz__title")
    ordering = ("-started_at",)
    autocomplete_fields = ("user", "quiz")
    readonly_fields = ("started_at",)
    inlines = [UserQuestionResponseInline]


@admin.register(UserQuestionResponse)
class UserQuestionResponseAdmin(admin.ModelAdmin):
    list_display = (
        "attempt",
        "question",
        "is_correct",
        "time_spent_seconds",
        "answered_at",
    )
    list_filter = ("is_correct",)
    search_fields = ("question__title",)
    ordering = ("answered_at",)
    autocomplete_fields = ("attempt", "question", "selected_choices")


@admin.register(UserProgress)
class UserProgressAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "sub_module",
        "accuracy",
        "questions_attempted",
        "questions_correct",
        "is_completed",
        "last_attempted",
    )
    list_filter = ("is_completed", "sub_module")
    search_fields = ("user__username", "sub_module__name")
    ordering = ("user", "sub_module")
    autocomplete_fields = ("user", "sub_module")
