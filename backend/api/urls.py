"""
URL configuration for Question Paper Generator API
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'classes', views.SchoolClassViewSet, basename='class')
router.register(r'chapters', views.ChapterViewSet, basename='chapter')
router.register(r'questions', views.QuestionViewSet, basename='question')
router.register(r'templates', views.PaperTemplateViewSet, basename='template')
router.register(r'papers', views.GeneratedPaperViewSet, basename='paper')

urlpatterns = [
    path('', include(router.urls)),
    path('dashboard/', views.dashboard_stats, name='dashboard'),
    path('weightage/', views.calculate_weightage, name='weightage'),
]
