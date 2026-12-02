from django.contrib import admin
from .models import Question, Choice, QuestionExplanation


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 1
    ordering = ("display_order",)


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title_short",
        "sub_module",
        "difficulty",
        "points",
        "is_active",
        "created_at",
    )
    list_filter = ("difficulty", "is_active", "sub_module")
    search_fields = ("title", "content")
    ordering = ("sub_module", "difficulty", "-created_at")
    autocomplete_fields = ("sub_module", "created_by")
    exclude = ('created_by', 'created_at', 'updated_at')
    readonly_fields = ("created_by", "created_at", "updated_at")
    inlines = [ChoiceInline]

    def title_short(self, obj):
        return obj.title[:50]
    title_short.short_description = "Title"


@admin.register(Choice)
class ChoiceAdmin(admin.ModelAdmin):
    list_display = ("id", "text_short", "question", "is_correct", "display_order")
    list_filter = ("is_correct",)
    search_fields = ("text",)
    ordering = ("question", "display_order")
    autocomplete_fields = ("question",)

    def text_short(self, obj):
        return obj.text[:40]
    text_short.short_description = "Choice"


@admin.register(QuestionExplanation)
class QuestionExplanationAdmin(admin.ModelAdmin):
    list_display = ("question",)
    search_fields = ("question__title",)
    autocomplete_fields = ("question",)
