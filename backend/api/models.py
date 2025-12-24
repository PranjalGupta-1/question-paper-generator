"""
Models for Question Paper Generator API
"""

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
import json


class SchoolClass(models.Model):
    """Represents a school class (e.g., Class 6, Class 7, etc.)"""
    
    name = models.CharField(max_length=50, unique=True)  # e.g., "Class-6"
    display_name = models.CharField(max_length=100)  # e.g., "Class 6 Mathematics"
    order = models.IntegerField(default=0)
    total_marks = models.IntegerField(default=80)
    description = models.TextField(blank=True, null=True)
    icon = models.CharField(max_length=50, default='📚')
    color = models.CharField(max_length=20, default='#667eea')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['order', 'name']
        verbose_name_plural = 'School Classes'
    
    def __str__(self):
        return self.display_name
    
    @property
    def total_questions(self):
        return Question.objects.filter(chapter__unit__school_class=self).count()
    
    @property
    def total_chapters(self):
        return Chapter.objects.filter(unit__school_class=self).count()


class Unit(models.Model):
    """Represents a unit within a class (e.g., Unit 1: Number System)"""
    
    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.CASCADE,
        related_name='units'
    )
    name = models.CharField(max_length=200)
    short_name = models.CharField(max_length=100, blank=True)
    weightage = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Percentage weightage for this unit"
    )
    order = models.IntegerField(default=0)
    description = models.TextField(blank=True, null=True)
    icon = models.CharField(max_length=50, default='📖')
    color = models.CharField(max_length=20, default='#764ba2')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['school_class', 'order', 'name']
        unique_together = ['school_class', 'name']
    
    def __str__(self):
        return f"{self.school_class.name} - {self.name}"
    
    @property
    def total_questions(self):
        return Question.objects.filter(chapter__unit=self).count()


class Chapter(models.Model):
    """Represents a chapter within a unit"""
    
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]
    
    unit = models.ForeignKey(
        Unit,
        on_delete=models.CASCADE,
        related_name='chapters'
    )
    name = models.CharField(max_length=200)
    normalized_name = models.CharField(max_length=200, blank=True)
    order = models.IntegerField(default=0)
    description = models.TextField(blank=True, null=True)
    icon = models.CharField(max_length=50, default='📄')
    difficulty_level = models.CharField(
        max_length=20,
        choices=DIFFICULTY_CHOICES,
        default='medium'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['unit', 'order', 'name']
    
    def __str__(self):
        return f"{self.unit.school_class.name} - {self.name}"
    
    def save(self, *args, **kwargs):
        # Auto-generate normalized name for searching
        if not self.normalized_name:
            self.normalized_name = self.name.lower().replace(' ', '_')
        super().save(*args, **kwargs)
    
    @property
    def total_questions(self):
        return self.questions.count()
    
    @property
    def school_class(self):
        return self.unit.school_class


class Question(models.Model):
    """Represents a question in the question bank"""
    
    SECTION_CHOICES = [
        ('A', 'Section A - MCQs (1 mark)'),
        ('B', 'Section B - Very Short Answer (2 marks)'),
        ('C', 'Section C - Short Answer (3 marks)'),
        ('D', 'Section D - Long Answer (5 marks)'),
        ('E', 'Section E - Case Study (4 marks)'),
    ]
    
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]
    
    chapter = models.ForeignKey(
        Chapter,
        on_delete=models.CASCADE,
        related_name='questions'
    )
    question_text = models.TextField()
    question_type = models.CharField(max_length=100, default='standard')
    section = models.CharField(max_length=1, choices=SECTION_CHOICES)
    question_subtype = models.CharField(max_length=100, blank=True, default='')
    marks = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)]
    )
    difficulty = models.CharField(
        max_length=20,
        choices=DIFFICULTY_CHOICES,
        default='medium'
    )
    options = models.TextField(blank=True, null=True, help_text="JSON array for MCQ options")
    correct_answer = models.TextField(blank=True, null=True)
    solution = models.TextField(blank=True, null=True)
    hints = models.TextField(blank=True, null=True)
    tags = models.TextField(blank=True, null=True, help_text="JSON array of tags")
    is_important = models.BooleanField(default=False)
    is_frequently_asked = models.BooleanField(default=False)
    times_used = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['chapter', 'section', 'marks', 'id']
    
    def __str__(self):
        return f"Q{self.id}: {self.question_text[:50]}..."
    
    @property
    def options_list(self):
        if self.options:
            try:
                return json.loads(self.options)
            except json.JSONDecodeError:
                return []
        return []
    
    @property
    def tags_list(self):
        if self.tags:
            try:
                return json.loads(self.tags)
            except json.JSONDecodeError:
                return []
        return []


class PaperTemplate(models.Model):
    """Template for generating question papers"""
    
    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.CASCADE,
        related_name='templates'
    )
    name = models.CharField(max_length=200)
    structure = models.TextField(help_text="JSON structure for paper format")
    total_marks = models.IntegerField(default=80)
    duration_minutes = models.IntegerField(default=180)
    instructions = models.TextField(blank=True, null=True)
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['school_class', 'name']
    
    def __str__(self):
        return f"{self.school_class.name} - {self.name}"


class GeneratedPaper(models.Model):
    """Stores generated question papers"""
    
    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.CASCADE,
        related_name='papers'
    )
    title = models.CharField(max_length=200)
    questions = models.ManyToManyField(Question, related_name='papers')
    total_marks = models.IntegerField()
    total_questions = models.IntegerField()
    duration_minutes = models.IntegerField(default=180)
    instructions = models.TextField(blank=True, null=True)
    metadata = models.TextField(blank=True, null=True, help_text="JSON metadata")
    is_draft = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} ({self.created_at.strftime('%Y-%m-%d')})"


class UserSelection(models.Model):
    """Tracks user's question selections (for session persistence)"""
    
    session_key = models.CharField(max_length=100)
    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.CASCADE,
        related_name='selections'
    )
    selected_questions = models.TextField(help_text="JSON array of question IDs")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['session_key', 'school_class']
    
    def __str__(self):
        return f"Selection for {self.school_class.name}"
