"""
Configuración de URLs para la aplicación dashboard.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ProjectViewSet,
    ActivityViewSet,
    IndicatorViewSet,
    ReportViewSet,
    DashboardViewSet
)

# Router para los ViewSets
router = DefaultRouter()
router.register(r'projects', ProjectViewSet, basename='project')
router.register(r'activities', ActivityViewSet, basename='activity')
router.register(r'indicators', IndicatorViewSet, basename='indicator')
router.register(r'reports', ReportViewSet, basename='report')
router.register(r'dashboard', DashboardViewSet, basename='dashboard')

app_name = 'reports'

urlpatterns = [
    path('', include(router.urls)),
]