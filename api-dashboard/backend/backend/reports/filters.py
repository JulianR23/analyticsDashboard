"""
Custom filters for REST API.

Implements filters using django-filter for advanced searches.
"""
from django_filters import rest_framework as filters
from dashboard.models import Project, Activity, Indicator, Report, ProjectStatus


class ProjectFilter(filters.FilterSet):
    """
    Filters for Project model.
    
    Allows filtering by:
    - Status (exact or multiple)
    - Date ranges (start and end)
    - Manager
    - Budget range
    - Progress range
    - Client
    """
    status = filters.MultipleChoiceFilter(
        field_name='status',
        choices=ProjectStatus.choices,
        help_text="Filter by one or more statuses"
    )
    start_date_from = filters.DateFilter(
        field_name='start_date',
        lookup_expr='gte',
        help_text="Projects starting from this date"
    )
    start_date_to = filters.DateFilter(
        field_name='start_date',
        lookup_expr='lte',
        help_text="Projects starting up to this date"
    )
    end_date_from = filters.DateFilter(
        field_name='end_date',
        lookup_expr='gte',
        help_text="Projects ending from this date"
    )
    end_date_to = filters.DateFilter(
        field_name='end_date',
        lookup_expr='lte',
        help_text="Projects ending up to this date"
    )
    manager = filters.NumberFilter(
        field_name='manager',
        help_text="Manager user ID"
    )
    budget_min = filters.NumberFilter(
        field_name='budget',
        lookup_expr='gte',
        help_text="Minimum budget"
    )
    budget_max = filters.NumberFilter(
        field_name='budget',
        lookup_expr='lte',
        help_text="Maximum budget"
    )
    client = filters.CharFilter(
        field_name='client',
        lookup_expr='icontains',
        help_text="Search by client name (contains)"
    )
    
    class Meta:
        model = Project
        fields = [
            'status',
            'start_date_from',
            'start_date_to',
            'end_date_from',
            'end_date_to',
            'manager',
            'budget_min',
            'budget_max',
            'client'
        ]


class ActivityFilter(filters.FilterSet):
    """
    Filters for Activity model.
    
    Allows filtering by:
    - Project
    - Status
    - Date ranges
    - Progress range
    """
    project = filters.NumberFilter(
        field_name='project',
        help_text="Project ID"
    )
    status = filters.MultipleChoiceFilter(
        field_name='status',
        choices=[
            ('PENDING', 'Pending'),
            ('IN_PROGRESS', 'In Progress'),
            ('COMPLETED', 'Completed'),
            ('BLOCKED', 'Blocked')
        ],
        help_text="Filter by one or more statuses"
    )
    start_date_from = filters.DateFilter(
        field_name='start_date',
        lookup_expr='gte',
        help_text="Activities starting from this date"
    )
    start_date_to = filters.DateFilter(
        field_name='start_date',
        lookup_expr='lte',
        help_text="Activities starting up to this date"
    )
    completion_percentage_min = filters.NumberFilter(
        field_name='completion_percentage',
        lookup_expr='gte',
        help_text="Minimum completion percentage"
    )
    completion_percentage_max = filters.NumberFilter(
        field_name='completion_percentage',
        lookup_expr='lte',
        help_text="Maximum completion percentage"
    )
    
    class Meta:
        model = Activity
        fields = [
            'project',
            'status',
            'start_date_from',
            'start_date_to',
            'completion_percentage_min',
            'completion_percentage_max'
        ]


class IndicatorFilter(filters.FilterSet):
    """
    Filters for Indicator model.
    
    Allows filtering by:
    - Activity
    - Project (through activity)
    - Type
    - Critical status
    - Frequency
    """
    activity = filters.NumberFilter(
        field_name='activity',
        help_text="Activity ID"
    )
    project = filters.NumberFilter(
        field_name='activity__project',
        help_text="Project ID"
    )
    type = filters.MultipleChoiceFilter(
        field_name='type',
        choices=[
            ('QUALITY', 'Quality'),
            ('TIME', 'Time'),
            ('COST', 'Cost'),
            ('SAFETY', 'Safety'),
            ('PRODUCTIVITY', 'Productivity')
        ],
        help_text="Filter by one or more types"
    )
    frequency = filters.ChoiceFilter(
        field_name='frequency',
        choices=[
            ('DAILY', 'Daily'),
            ('WEEKLY', 'Weekly'),
            ('BIWEEKLY', 'Biweekly'),
            ('MONTHLY', 'Monthly')
        ],
        help_text="Measurement frequency"
    )
    
    class Meta:
        model = Indicator
        fields = [
            'activity',
            'project',
            'type',
            'frequency'
        ]


class ReportFilter(filters.FilterSet):
    """
    Filters for Report model.
    
    Allows filtering by:
    - Indicator
    - Date range
    - User
    """
    indicator = filters.NumberFilter(
        field_name='indicator',
        help_text="Indicator ID"
    )
    date_from = filters.DateFilter(
        field_name='date',
        lookup_expr='gte',
        help_text="Reports from this date"
    )
    date_to = filters.DateFilter(
        field_name='date',
        lookup_expr='lte',
        help_text="Reports up to this date"
    )
    user = filters.NumberFilter(
        field_name='user',
        help_text="User ID who created the report"
    )
    
    class Meta:
        model = Report
        fields = [
            'indicator',
            'date_from',
            'date_to',
            'user'
        ]