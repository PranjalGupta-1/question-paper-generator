"""
Django Admin configuration for Question Paper Generator
"""

from django.contrib import admin
from .models import SchoolClass, Unit, Chapter, Question, PaperTemplate, GeneratedPaper


@admin.register(SchoolClass)
class SchoolClassAdmin(admin.ModelAdmin):
    list_display = ['name', 'display_name', 'order', 'total_marks', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'display_name']
    ordering = ['order', 'name']


@admin.register(Unit)
class UnitAdmin(admin.ModelAdmin):
    list_display = ['name', 'school_class', 'weightage', 'order', 'created_at']
    list_filter = ['school_class', 'created_at']
    search_fields = ['name', 'school_class__name']
    ordering = ['school_class', 'order', 'name']


@admin.register(Chapter)
class ChapterAdmin(admin.ModelAdmin):
    list_display = ['name', 'unit', 'difficulty_level', 'order', 'created_at']
    list_filter = ['unit__school_class', 'difficulty_level', 'created_at']
    search_fields = ['name', 'unit__name', 'unit__school_class__name']
    ordering = ['unit__school_class', 'unit', 'order', 'name']


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['id', 'short_question', 'chapter', 'section', 'marks', 'difficulty', 'is_important']
    list_filter = ['section', 'marks', 'difficulty', 'is_important', 'is_frequently_asked', 'chapter__unit__school_class']
    search_fields = ['question_text', 'chapter__name']
    ordering = ['chapter', 'section', 'marks']
    
    def short_question(self, obj):
        return obj.question_text[:80] + '...' if len(obj.question_text) > 80 else obj.question_text
    short_question.short_description = 'Question'


@admin.register(PaperTemplate)
class PaperTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'school_class', 'total_marks', 'duration_minutes', 'is_default']
    list_filter = ['school_class', 'is_default']
    search_fields = ['name', 'school_class__name']


@admin.register(GeneratedPaper)
class GeneratedPaperAdmin(admin.ModelAdmin):
    list_display = ['title', 'school_class', 'total_marks', 'total_questions', 'is_draft', 'created_at']
    list_filter = ['school_class', 'is_draft', 'created_at']
    search_fields = ['title', 'school_class__name']
    ordering = ['-created_at']
