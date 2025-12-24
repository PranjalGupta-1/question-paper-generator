"""
Serializers for Question Paper Generator API
"""

from rest_framework import serializers
from .models import SchoolClass, Unit, Chapter, Question, PaperTemplate, GeneratedPaper


class QuestionSerializer(serializers.ModelSerializer):
    """Serializer for Question model"""
    
    chapter_name = serializers.CharField(source='chapter.name', read_only=True)
    unit_name = serializers.CharField(source='chapter.unit.name', read_only=True)
    class_name = serializers.CharField(source='chapter.unit.school_class.name', read_only=True)
    
    class Meta:
        model = Question
        fields = [
            'id', 'question_text', 'question_type', 'section', 'question_subtype',
            'marks', 'difficulty', 'options', 'correct_answer', 'solution',
            'hints', 'tags', 'is_important', 'is_frequently_asked', 'times_used',
            'chapter', 'chapter_name', 'unit_name', 'class_name',
            'created_at', 'updated_at'
        ]


class QuestionListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for listing questions"""
    
    chapter = serializers.CharField(source='chapter.name', read_only=True)
    unit = serializers.CharField(source='chapter.unit.name', read_only=True)
    
    class Meta:
        model = Question
        fields = [
            'id', 'question_text', 'section', 'marks', 'difficulty',
            'chapter', 'unit', 'is_important', 'is_frequently_asked', 'options'
        ]


class ChapterSerializer(serializers.ModelSerializer):
    """Serializer for Chapter model"""
    
    total_questions = serializers.IntegerField(read_only=True)
    questions = QuestionListSerializer(many=True, read_only=True)
    unit_name = serializers.CharField(source='unit.name', read_only=True)
    class_name = serializers.CharField(source='unit.school_class.name', read_only=True)
    
    class Meta:
        model = Chapter
        fields = [
            'id', 'name', 'normalized_name', 'order', 'description',
            'icon', 'difficulty_level', 'unit', 'unit_name', 'class_name',
            'total_questions', 'questions', 'created_at', 'updated_at'
        ]


class ChapterListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for listing chapters"""
    
    total_questions = serializers.SerializerMethodField()
    question_counts = serializers.SerializerMethodField()
    
    class Meta:
        model = Chapter
        fields = [
            'id', 'name', 'normalized_name', 'order', 'icon',
            'difficulty_level', 'total_questions', 'question_counts'
        ]
    
    def get_total_questions(self, obj):
        return obj.questions.count()
    
    def get_question_counts(self, obj):
        """Get question counts by section"""
        counts = {}
        for section_code, section_name in Question.SECTION_CHOICES:
            counts[section_code] = obj.questions.filter(section=section_code).count()
        return counts


class UnitSerializer(serializers.ModelSerializer):
    """Serializer for Unit model"""
    
    chapters = ChapterListSerializer(many=True, read_only=True)
    total_questions = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Unit
        fields = [
            'id', 'name', 'short_name', 'weightage', 'order', 'description',
            'icon', 'color', 'chapters', 'total_questions',
            'created_at', 'updated_at'
        ]


class SchoolClassSerializer(serializers.ModelSerializer):
    """Serializer for SchoolClass model"""
    
    total_questions = serializers.IntegerField(read_only=True)
    total_chapters = serializers.IntegerField(read_only=True)
    units = UnitSerializer(many=True, read_only=True)
    
    class Meta:
        model = SchoolClass
        fields = [
            'id', 'name', 'display_name', 'order', 'total_marks',
            'description', 'icon', 'color', 'total_questions',
            'total_chapters', 'units', 'created_at', 'updated_at'
        ]


class SchoolClassListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for listing classes"""
    
    total_questions = serializers.SerializerMethodField()
    total_chapters = serializers.SerializerMethodField()
    total_units = serializers.SerializerMethodField()
    
    class Meta:
        model = SchoolClass
        fields = [
            'id', 'name', 'display_name', 'order', 'total_marks',
            'icon', 'color', 'total_questions', 'total_chapters', 'total_units'
        ]
    
    def get_total_questions(self, obj):
        return Question.objects.filter(chapter__unit__school_class=obj).count()
    
    def get_total_chapters(self, obj):
        return Chapter.objects.filter(unit__school_class=obj).count()
    
    def get_total_units(self, obj):
        return obj.units.count()


class PaperTemplateSerializer(serializers.ModelSerializer):
    """Serializer for PaperTemplate model"""
    
    class_name = serializers.CharField(source='school_class.display_name', read_only=True)
    
    class Meta:
        model = PaperTemplate
        fields = [
            'id', 'name', 'structure', 'total_marks', 'duration_minutes',
            'instructions', 'is_default', 'school_class', 'class_name',
            'created_at', 'updated_at'
        ]


class GeneratedPaperSerializer(serializers.ModelSerializer):
    """Serializer for GeneratedPaper model"""
    
    questions = QuestionListSerializer(many=True, read_only=True)
    class_name = serializers.CharField(source='school_class.display_name', read_only=True)
    
    class Meta:
        model = GeneratedPaper
        fields = [
            'id', 'title', 'questions', 'total_marks', 'total_questions',
            'duration_minutes', 'instructions', 'metadata', 'is_draft',
            'school_class', 'class_name', 'created_at', 'updated_at'
        ]


class WeightageSerializer(serializers.Serializer):
    """Serializer for weightage calculations"""
    
    unit_id = serializers.IntegerField()
    unit_name = serializers.CharField()
    weightage = serializers.IntegerField()
    marks_allocated = serializers.FloatField()
    questions_count = serializers.IntegerField()


class DashboardStatsSerializer(serializers.Serializer):
    """Serializer for dashboard statistics"""
    
    total_classes = serializers.IntegerField()
    total_questions = serializers.IntegerField()
    total_chapters = serializers.IntegerField()
    total_units = serializers.IntegerField()
    questions_by_section = serializers.DictField()
    questions_by_difficulty = serializers.DictField()
    recent_papers = GeneratedPaperSerializer(many=True)
