"""
ViewSets for the Dashboard Analytics REST API.

Implements well-designed endpoints with optimized queries using annotate/aggregate.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.filters import OrderingFilter, SearchFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import (
    Count, Avg, Q, F, Sum, Max, Min,
    Prefetch, OuterRef, Subquery, DecimalField
)
from django.db.models.functions import Coalesce
from django.utils import timezone
from decimal import Decimal

from dashboard.models import Project, Activity, Indicator, Report, ProjectStatus
from .serializers import (
    ProjectSerializer,
    ProjectListSerializer,
    ActivitySerializer,
    ActivityListSerializer,
    IndicatorSerializer,
    IndicatorListSerializer,
    ReportSerializer,
    DashboardSummarySerializer
)
from .filters import ProjectFilter, ActivityFilter, IndicatorFilter, ReportFilter
from dashboard.pagination import StandardResultsSetPagination


class ProjectViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing projects.
    
    Provides complete CRUD operations with filters, search, ordering,
    and optimized queries using select_related, prefetch_related, and annotate.
    
    list: Returns project list with basic statistics
    retrieve: Returns complete project details with all relationships
    create: Creates a new project
    update: Updates an existing project
    partial_update: Partially updates a project
    destroy: Deletes a project (only if it has no activities)
    """
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = ProjectFilter
    search_fields = ['name', 'description', 'client', 'location']
    ordering_fields = [
        'name', 'start_date', 'end_date', 'budget',
        'status', 'created_at', 'actual_progress', 'performance'
    ]
    ordering = ['-created_at']
    pagination_class = StandardResultsSetPagination
    
    def get_queryset(self):
        """
        Returns optimized queryset with annotations and prefetched relationships.
        
        Optimizations:
        - select_related: For ForeignKey relationships (manager)
        - prefetch_related: For Many relationships (activities, indicators)
        - annotate: For aggregated calculations (counts, progress, performance)
        """
        # Subquery to get latest report for each indicator
        latest_report = Report.objects.filter(
            indicator=OuterRef('pk')
        ).order_by('-date')
        
        # Prefetch activities with their indicators and statistics
        activities_prefetch = Prefetch(
            'activities',
            queryset=Activity.objects.select_related('project').annotate(
                total_indicators=Count('indicators'),
                critical_indicators=Count(
                    'indicators',
                    filter=Q(
                        indicators__reports__value__lt=F('indicators__minimum_threshold'),
                        indicators__reports__date=Subquery(
                            latest_report.values('date')[:1]
                        )
                    )
                )
            )
        )
        
        queryset = Project.objects.select_related('manager').prefetch_related(
            activities_prefetch,
            'activities__indicators',
            'activities__indicators__reports'
        ).annotate(
            # Activity statistics
            total_activities=Count('activities'),
            completed_activities=Count(
                'activities',
                filter=Q(activities__status='COMPLETED')
            ),
            
            # Indicator statistics
            total_indicators=Count('activities__indicators'),
            critical_indicators=Count(
                'activities__indicators',
                filter=Q(
                    activities__indicators__reports__value__lt=F(
                        'activities__indicators__minimum_threshold'
                    ),
                    activities__indicators__reports__date=Subquery(
                        latest_report.values('date')[:1]
                    )
                )
            )
        )
        
        return queryset
    
    def get_serializer_class(self):
        """Returns appropriate serializer based on action."""
        if self.action == 'list':
            return ProjectListSerializer
        return ProjectSerializer
    
    def perform_destroy(self, instance):
        """
        Validates before deleting a project.
        Prevents deletion of projects with activities.
        """
        if instance.activities.exists():
            from rest_framework.exceptions import ValidationError
            raise ValidationError({
                'detail': 'Cannot delete a project with associated activities.'
            })
        instance.delete()
    
    @action(detail=True, methods=['get'])
    def statistics(self, request, pk=None):
        """
        Returns detailed project statistics.
        
        GET /api/projects/{id}/statistics/
        """
        project = self.get_object()
        
        # Optimized queries with aggregations
        stats = {
            'project': {
                'id': project.id,
                'name': project.name,
                'status': project.get_status_display(),
            },
            'progress': {
                'expected': project.expected_progress,
                'actual': project.actual_progress,
                'performance': project.performance,
                'total_days': project.total_days,
                'elapsed_days': project.elapsed_days,
            },
            'activities': {
                'total': project.activities.count(),
                'by_status': dict(
                    project.activities.values('status').annotate(
                        total=Count('id')
                    ).values_list('status', 'total')
                ),
                'average_completion': project.activities.aggregate(
                    average=Avg('completion_percentage')
                )['average'] or 0,
            },
            'indicators': {
                'total': Indicator.objects.filter(
                    activity__project=project
                ).count(),
                'critical': project.critical_indicators,
                'by_type': dict(
                    Indicator.objects.filter(
                        activity__project=project
                    ).values('type').annotate(
                        total=Count('id')
                    ).values_list('type', 'total')
                ),
            },
            'budget': {
                'total': float(project.budget),
                'spent': 0,  # Would include actual cost calculation
                'remaining': float(project.budget),
            }
        }
        
        return Response(stats)
    
    @action(detail=True, methods=['post'])
    def change_status(self, request, pk=None):
        """
        Changes project status with business validations.
        
        POST /api/projects/{id}/change_status/
        Body: {"status": "IN_PROGRESS"}
        """
        project = self.get_object()
        new_status = request.data.get('status')
        
        if not new_status:
            return Response(
                {'error': 'Must provide new status.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if new_status not in dict(ProjectStatus.choices):
            return Response(
                {'error': f'Invalid status. Allowed statuses: {", ".join(dict(ProjectStatus.choices).keys())}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Valid status transitions
        valid_transitions = {
            'PLANNING': ['IN_PROGRESS', 'CANCELLED'],
            'IN_PROGRESS': ['PAUSED', 'COMPLETED', 'CANCELLED'],
            'PAUSED': ['IN_PROGRESS', 'CANCELLED'],
            'COMPLETED': [],
            'CANCELLED': [],
        }
        
        if new_status not in valid_transitions.get(project.status, []):
            return Response(
                {
                    'error': f'Cannot change from {project.get_status_display()} to {dict(ProjectStatus.choices)[new_status]}.'
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        project.status = new_status
        project.save()
        
        serializer = self.get_serializer(project)
        return Response(serializer.data)


class ActivityViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing activities.
    
    Provides CRUD operations with filters and optimized queries.
    """
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = ActivityFilter
    search_fields = ['name', 'description']
    ordering_fields = [
        'name', 'start_date', 'end_date', 'status',
        'completion_percentage', 'weight', 'created_at'
    ]
    ordering = ['project', 'start_date']
    pagination_class = StandardResultsSetPagination
    
    def get_queryset(self):
        """Returns optimized queryset with relationships and annotations."""
        latest_report = Report.objects.filter(
            indicator=OuterRef('pk')
        ).order_by('-date')
        
        queryset = Activity.objects.select_related(
            'project',
            'project__manager'
        ).prefetch_related(
            Prefetch(
                'indicators',
                queryset=Indicator.objects.annotate(
                    latest_report=Subquery(
                        latest_report.values('value')[:1],
                        output_field=DecimalField()
                    )
                )
            )
        ).annotate(
            total_indicators=Count('indicators'),
            critical_indicators=Count(
                'indicators',
                filter=Q(
                    indicators__reports__value__lt=F('indicators__minimum_threshold'),
                    indicators__reports__date=Subquery(
                        latest_report.values('date')[:1]
                    )
                )
            )
        )
        
        return queryset
    
    def get_serializer_class(self):
        """Returns appropriate serializer based on action."""
        if self.action == 'list':
            return ActivityListSerializer
        return ActivitySerializer
    
    @action(detail=True, methods=['post'])
    def update_progress(self, request, pk=None):
        """
        Updates activity completion percentage.
        
        POST /api/activities/{id}/update_progress/
        Body: {"completion_percentage": 75.5}
        """
        activity = self.get_object()
        percentage = request.data.get('completion_percentage')
        
        if percentage is None:
            return Response(
                {'error': 'Must provide completion percentage.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            percentage = Decimal(str(percentage))
            if not (0 <= percentage <= 100):
                raise ValueError()
        except (ValueError, TypeError):
            return Response(
                {'error': 'Percentage must be a number between 0 and 100.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        activity.completion_percentage = percentage
        
        # Auto-update status based on progress
        if percentage == 0:
            activity.status = 'PENDING'
        elif percentage == 100:
            activity.status = 'COMPLETED'
        else:
            activity.status = 'IN_PROGRESS'
        
        activity.save()
        
        serializer = self.get_serializer(activity)
        return Response(serializer.data)


class IndicatorViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing indicators.
    
    Provides CRUD operations with optimized report queries.
    """
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = IndicatorFilter
    search_fields = ['name', 'description']
    ordering_fields = [
        'name', 'type', 'target_value', 'minimum_threshold',
        'frequency', 'created_at'
    ]
    ordering = ['activity', 'type', 'name']
    pagination_class = StandardResultsSetPagination
    
    def get_queryset(self):
        """Returns optimized queryset with latest report and statistics."""
        latest_report_subquery = Report.objects.filter(
            indicator=OuterRef('pk')
        ).order_by('-date')
        
        queryset = Indicator.objects.select_related(
            'activity',
            'activity__project',
            'activity__project__manager'
        ).prefetch_related(
            Prefetch(
                'reports',
                queryset=Report.objects.select_related('user').order_by('-date')[:1],
                to_attr='latest_report'
            )
        ).annotate(
            total_reports=Count('reports')
        )
        
        return queryset
    
    def get_serializer_class(self):
        """Returns appropriate serializer based on action."""
        if self.action == 'list':
            return IndicatorListSerializer
        return IndicatorSerializer
    
    @action(detail=False, methods=['get'])
    def critical(self, request):
        """
        Returns all critical indicators.
        
        GET /api/indicators/critical/
        """
        # Optimized query for critical indicators
        latest_report = Report.objects.filter(
            indicator=OuterRef('pk')
        ).order_by('-date')
        
        critical_indicators = self.get_queryset().filter(
            reports__value__lt=F('minimum_threshold'),
            reports__date=Subquery(latest_report.values('date')[:1])
        ).distinct()
        
        serializer = IndicatorListSerializer(critical_indicators, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def create_report(self, request, pk=None):
        """
        Creates a new report for the indicator.
        
        POST /api/indicators/{id}/create_report/
        Body: {
            "date": "2025-01-29",
            "value": 85.5,
            "observations": "Regular measurement"
        }
        """
        indicator = self.get_object()
        
        data = request.data.copy()
        data['indicator'] = indicator.id
        data['user'] = request.user.id
        
        serializer = ReportSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ReportViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing indicator reports.
    
    Provides CRUD operations with filters by date and indicator.
    """
    serializer_class = ReportSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = ReportFilter
    ordering_fields = ['date', 'value', 'created_at']
    ordering = ['-date', '-created_at']
    pagination_class = StandardResultsSetPagination
    
    def get_queryset(self):
        """Returns optimized queryset with relationships."""
        return Report.objects.select_related(
            'indicator',
            'indicator__activity',
            'indicator__activity__project',
            'user'
        )
    
    def perform_create(self, serializer):
        """Assigns current user when creating a report."""
        serializer.save(user=self.request.user)


class DashboardViewSet(viewsets.ViewSet):
    """
    ViewSet for analytics dashboard.
    
    Provides endpoints with aggregated data and system KPIs.
    """
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def summary(self, request):
        """
        Returns general dashboard summary with main KPIs.
        
        GET /api/dashboard/summary/
        
        Returns:
        - Total active projects
        - Average progress per project
        - Top 5 projects by performance
        - Critical indicators (below threshold)
        """
        # 1. Total active projects (for KPI)
        active_projects = Project.objects.filter(
            status__in=['PLANNING', 'IN_PROGRESS']
        )

        total_active_projects = active_projects.count()

        # 2. Average progress: compute across ALL projects (not only active)
        # so the dashboard reflects completed projects as well.
        all_projects = Project.objects.all()

        projects_with_progress = []
        for project in all_projects:
            projects_with_progress.append(project.actual_progress)

        average_progress = (
            sum(projects_with_progress) / len(projects_with_progress)
            if projects_with_progress else 0.0
        )

        # 3. Top 5 projects by performance (consider all projects)
        # Annotate needed statistics
        projects_ranking = all_projects.select_related('manager').annotate(
            total_activities=Count('activities'),
            critical_indicators=Count(
                'activities__indicators',
                filter=Q(
                    activities__indicators__reports__value__lt=F(
                        'activities__indicators__minimum_threshold'
                    ),
                    activities__indicators__reports__date=Subquery(
                        Report.objects.filter(
                            indicator=OuterRef('activities__indicators__pk')
                        ).order_by('-date').values('date')[:1]
                    )
                )
            )
        )
        
        # Sort by performance (calculated in model property)
        top_projects = sorted(
            projects_ranking,
            key=lambda p: p.performance,
            reverse=True
        )[:5]
        
        # 4. Critical indicators
        latest_report = Report.objects.filter(
            indicator=OuterRef('pk')
        ).order_by('-date')
        
        critical_indicators = Indicator.objects.select_related(
            'activity',
            'activity__project'
        ).filter(
            reports__value__lt=F('minimum_threshold'),
            reports__date=Subquery(latest_report.values('date')[:1])
        ).distinct()
        
        # 5. Delayed projects (performance < 90%)
        delayed_projects = sum(
            1 for p in active_projects if p.performance < 90
        )
        
        # 6. Total budget of active projects
        total_active_budget = active_projects.aggregate(
            total=Coalesce(Sum('budget'), Decimal('0.00'))
        )['total']
        
        # Serialize data
        data = {
            'total_active_projects': total_active_projects,
            'average_progress': round(average_progress, 2),
            'top_projects': ProjectListSerializer(top_projects, many=True).data,
            'critical_indicators': IndicatorListSerializer(
                critical_indicators,
                many=True
            ).data,
            'total_critical_indicators': critical_indicators.count(),
            'delayed_projects': delayed_projects,
            'total_active_budget': total_active_budget,
        }
        
        return Response(data)