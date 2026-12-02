from django.contrib import admin
from .models import Grade, Module, SubModule


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)
    ordering = ("name",)


class ModuleInline(admin.TabularInline):
    model = Module
    extra = 0
    show_change_link = True


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "grade", "is_active")
    list_filter = ("grade", "is_active")
    search_fields = ("name", "grade__name")
    ordering = ("grade", "name")
    autocomplete_fields = ("grade",)


class SubModuleInline(admin.TabularInline):
    model = SubModule
    extra = 0
    show_change_link = True


@admin.register(SubModule)
class SubModuleAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "module", "is_active", "created_at")
    list_filter = ("module", "is_active")
    search_fields = ("name", "module__name")
    ordering = ("module", "name")
    autocomplete_fields = ("module",)
    readonly_fields = ("created_at",)
