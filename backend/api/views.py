"""
Views for Question Paper Generator API
"""

from rest_framework import viewsets, status
from rest_framework.decorators import api_view, action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404

from .models import SchoolClass, Unit, Chapter, Question, PaperTemplate, GeneratedPaper
from .serializers import (
    SchoolClassSerializer, SchoolClassListSerializer,
    UnitSerializer, ChapterSerializer, ChapterListSerializer,
    QuestionSerializer, QuestionListSerializer,
    PaperTemplateSerializer, GeneratedPaperSerializer,
    WeightageSerializer, DashboardStatsSerializer
)


class SchoolClassViewSet(viewsets.ModelViewSet):
    """ViewSet for SchoolClass model"""
    
    queryset = SchoolClass.objects.all()
    
    def get_serializer_class(self):
        if self.action == 'list':
            return SchoolClassListSerializer
        return SchoolClassSerializer
    
    @action(detail=True, methods=['get'])
    def weightage(self, request, pk=None):
        """Get unit weightage for a class"""
        school_class = self.get_object()
        units = school_class.units.all()
        
        weightage_data = []
        for unit in units:
            question_count = Question.objects.filter(chapter__unit=unit).count()
            weightage_data.append({
                'unit_id': unit.id,
                'unit_name': unit.name,
                'weightage': unit.weightage,
                'marks_allocated': (unit.weightage / 100) * school_class.total_marks,
                'questions_count': question_count,
            })
        
        return Response(weightage_data)
    
    @action(detail=True, methods=['get'])
    def statistics(self, request, pk=None):
        """Get detailed statistics for a class"""
        school_class = self.get_object()
        
        # Questions by section
        sections = Question.objects.filter(
            chapter__unit__school_class=school_class
        ).values('section').annotate(count=Count('id'))
        
        questions_by_section = {s['section']: s['count'] for s in sections}
        
        # Questions by difficulty
        difficulties = Question.objects.filter(
            chapter__unit__school_class=school_class
        ).values('difficulty').annotate(count=Count('id'))
        
        questions_by_difficulty = {d['difficulty']: d['count'] for d in difficulties}
        
        # Questions by chapter
        chapters = Chapter.objects.filter(
            unit__school_class=school_class
        ).annotate(question_count=Count('questions'))
        
        chapters_data = [{
            'id': c.id,
            'name': c.name,
            'unit': c.unit.name,
            'question_count': c.question_count
        } for c in chapters]
        
        return Response({
            'total_questions': Question.objects.filter(
                chapter__unit__school_class=school_class
            ).count(),
            'total_chapters': Chapter.objects.filter(
                unit__school_class=school_class
            ).count(),
            'total_units': school_class.units.count(),
            'questions_by_section': questions_by_section,
            'questions_by_difficulty': questions_by_difficulty,
            'chapters': chapters_data,
        })


class ChapterViewSet(viewsets.ModelViewSet):
    """ViewSet for Chapter model"""
    
    queryset = Chapter.objects.all()
    
    def get_serializer_class(self):
        if self.action == 'list':
            return ChapterListSerializer
        return ChapterSerializer
    
    def get_queryset(self):
        queryset = Chapter.objects.all()
        
        # Filter by class
        class_id = self.request.query_params.get('class_id')
        if class_id:
            queryset = queryset.filter(unit__school_class_id=class_id)
        
        # Filter by unit
        unit_id = self.request.query_params.get('unit_id')
        if unit_id:
            queryset = queryset.filter(unit_id=unit_id)
        
        return queryset.select_related('unit', 'unit__school_class')


class QuestionViewSet(viewsets.ModelViewSet):
    """ViewSet for Question model"""
    
    queryset = Question.objects.all()
    
    def get_serializer_class(self):
        if self.action == 'list':
            return QuestionListSerializer
        return QuestionSerializer
    
    def get_queryset(self):
        queryset = Question.objects.all()
        
        # Filter by class
        class_id = self.request.query_params.get('class_id')
        if class_id:
            queryset = queryset.filter(chapter__unit__school_class_id=class_id)
        
        # Filter by chapter
        chapter_id = self.request.query_params.get('chapter_id')
        if chapter_id:
            queryset = queryset.filter(chapter_id=chapter_id)
        
        # Filter by unit
        unit_id = self.request.query_params.get('unit_id')
        if unit_id:
            queryset = queryset.filter(chapter__unit_id=unit_id)
        
        # Filter by section
        section = self.request.query_params.get('section')
        if section:
            queryset = queryset.filter(section=section)
        
        # Filter by difficulty
        difficulty = self.request.query_params.get('difficulty')
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)
        
        # Filter by marks
        marks = self.request.query_params.get('marks')
        if marks:
            queryset = queryset.filter(marks=marks)
        
        # Search
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(question_text__icontains=search) |
                Q(chapter__name__icontains=search) |
                Q(tags__icontains=search)
            )
        
        # Filter important
        important = self.request.query_params.get('important')
        if important and important.lower() == 'true':
            queryset = queryset.filter(is_important=True)
        
        return queryset.select_related('chapter', 'chapter__unit', 'chapter__unit__school_class')


class PaperTemplateViewSet(viewsets.ModelViewSet):
    """ViewSet for PaperTemplate model"""
    
    queryset = PaperTemplate.objects.all()
    serializer_class = PaperTemplateSerializer
    
    def get_queryset(self):
        queryset = PaperTemplate.objects.all()
        
        class_id = self.request.query_params.get('class_id')
        if class_id:
            queryset = queryset.filter(school_class_id=class_id)
        
        return queryset


class GeneratedPaperViewSet(viewsets.ModelViewSet):
    """ViewSet for GeneratedPaper model"""
    
    queryset = GeneratedPaper.objects.all()
    serializer_class = GeneratedPaperSerializer
    
    def get_queryset(self):
        queryset = GeneratedPaper.objects.all()
        
        class_id = self.request.query_params.get('class_id')
        if class_id:
            queryset = queryset.filter(school_class_id=class_id)
        
        return queryset.prefetch_related('questions')
    
    @action(detail=False, methods=['post'])
    def generate(self, request):
        """Generate a new question paper"""
        data = request.data
        
        class_id = data.get('class_id')
        question_ids = data.get('question_ids', [])
        title = data.get('title', 'Question Paper')
        instructions = data.get('instructions', '')
        
        if not class_id:
            return Response(
                {'error': 'class_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        school_class = get_object_or_404(SchoolClass, id=class_id)
        questions = Question.objects.filter(id__in=question_ids)
        
        total_marks = sum(q.marks for q in questions)
        
        paper = GeneratedPaper.objects.create(
            school_class=school_class,
            title=title,
            total_marks=total_marks,
            total_questions=questions.count(),
            instructions=instructions,
        )
        paper.questions.set(questions)
        
        # Update times_used for each question
        questions.update(times_used=models.F('times_used') + 1)
        
        serializer = GeneratedPaperSerializer(paper)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
def dashboard_stats(request):
    """Get dashboard statistics"""
    
    total_classes = SchoolClass.objects.count()
    total_questions = Question.objects.count()
    total_chapters = Chapter.objects.count()
    total_units = Unit.objects.count()
    
    # Questions by section
    sections = Question.objects.values('section').annotate(count=Count('id'))
    questions_by_section = {s['section']: s['count'] for s in sections}
    
    # Questions by difficulty
    difficulties = Question.objects.values('difficulty').annotate(count=Count('id'))
    questions_by_difficulty = {d['difficulty']: d['count'] for d in difficulties}
    
    # Recent papers
    recent_papers = GeneratedPaper.objects.order_by('-created_at')[:5]
    papers_serializer = GeneratedPaperSerializer(recent_papers, many=True)
    
    # Questions by class
    classes = SchoolClass.objects.annotate(
        question_count=Count('units__chapters__questions')
    ).values('name', 'display_name', 'question_count')
    
    return Response({
        'total_classes': total_classes,
        'total_questions': total_questions,
        'total_chapters': total_chapters,
        'total_units': total_units,
        'questions_by_section': questions_by_section,
        'questions_by_difficulty': questions_by_difficulty,
        'questions_by_class': list(classes),
        'recent_papers': papers_serializer.data,
    })


@api_view(['POST'])
def calculate_weightage(request):
    """Calculate marks distribution based on unit weightage"""
    
    data = request.data
    class_id = data.get('class_id')
    total_marks = data.get('total_marks', 80)
    
    if not class_id:
        return Response(
            {'error': 'class_id is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    school_class = get_object_or_404(SchoolClass, id=class_id)
    units = school_class.units.all()
    
    distribution = []
    for unit in units:
        marks_for_unit = (unit.weightage / 100) * total_marks
        questions = Question.objects.filter(chapter__unit=unit)
        
        distribution.append({
            'unit_id': unit.id,
            'unit_name': unit.name,
            'weightage': unit.weightage,
            'marks_allocated': round(marks_for_unit, 1),
            'available_questions': questions.count(),
            'sections': {
                section: questions.filter(section=section).count()
                for section, _ in Question.SECTION_CHOICES
            }
        })
    
    return Response({
        'class_id': class_id,
        'class_name': school_class.display_name,
        'total_marks': total_marks,
        'distribution': distribution,
    })
