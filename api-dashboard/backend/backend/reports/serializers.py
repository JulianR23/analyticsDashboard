"""
Serializers for the Dashboard Analytics REST API.

Implements robust business validations and clear error messages.
"""
from rest_framework import serializers
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal
from dashboard.models import Project, Activity, Indicator, Report


class UserSerializer(serializers.ModelSerializer):
    """Basic serializer for user."""
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id']


class ReportSerializer(serializers.ModelSerializer):
    """
    Serializer for Report with business validations.
    """
    user_name = serializers.CharField(
        source='user.get_full_name',
        read_only=True
    )
    indicator_name = serializers.CharField(
        source='indicator.name',
        read_only=True
    )
    is_critical = serializers.SerializerMethodField()
    
    class Meta:
        model = Report
        fields = [
            'id',
            'indicator',
            'indicator_name',
            'date',
            'value',
            'observations',
            'user',
            'user_name',
            'is_critical',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_is_critical(self, obj):
        """Determine if value is below threshold."""
        return obj.value < obj.indicator.minimum_threshold
    
    def validate_date(self, value):
        """Validate that date is valid."""
        if value > timezone.now().date():
            raise serializers.ValidationError(
                "Cannot create a report with a future date."
            )
        return value
    
    def validate(self, data):
        """Cross-field validations."""
        indicator = data.get('indicator')
        date = data.get('date')
        
        if indicator and date:
            activity = indicator.activity
            
            # Validate date range
            if date < activity.start_date:
                raise serializers.ValidationError({
                    'date': f'Date must be after activity start date ({activity.start_date}).'
                })
            
            if date > activity.end_date:
                raise serializers.ValidationError({
                    'date': f'Date cannot be after activity end date ({activity.end_date}).'
                })
            
            # Validate duplicates (only on create)
            if not self.instance:
                exists = Report.objects.filter(
                    indicator=indicator,
                    date=date
                ).exists()
                
                if exists:
                    raise serializers.ValidationError({
                        'date': 'A report already exists for this indicator on this date.'
                    })
        
        return data


class IndicatorSerializer(serializers.ModelSerializer):
    """
    Serializer for Indicator with validations and calculated fields.
    """
    activity_name = serializers.CharField(
        source='activity.name',
        read_only=True
    )
    project_name = serializers.CharField(
        source='activity.project.name',
        read_only=True
    )
    current_value = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True
    )
    is_critical = serializers.BooleanField(read_only=True)
    achievement_percentage = serializers.FloatField(read_only=True)
    latest_report = ReportSerializer(read_only=True)
    total_reports = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Indicator
        fields = [
            'id',
            'activity',
            'activity_name',
            'project_name',
            'name',
            'type',
            'description',
            'target_value',
            'minimum_threshold',
            'unit',
            'frequency',
            'current_value',
            'is_critical',
            'achievement_percentage',
            'latest_report',
            'total_reports',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_minimum_threshold(self, value):
        """Validate that minimum threshold is positive."""
        if value < 0:
            raise serializers.ValidationError(
                "Minimum threshold must be a positive value."
            )
        return value
    
    def validate_target_value(self, value):
        """Validate that target value is positive."""
        if value <= 0:
            raise serializers.ValidationError(
                "Target value must be greater than zero."
            )
        return value
    
    def validate(self, data):
        """Cross-field validations."""
        minimum_threshold = data.get('minimum_threshold')
        target_value = data.get('target_value')
        
        # Get current values on update if not provided
        if self.instance:
            minimum_threshold = minimum_threshold or self.instance.minimum_threshold
            target_value = target_value or self.instance.target_value
        
        if minimum_threshold and target_value:
            if minimum_threshold > target_value:
                raise serializers.ValidationError({
                    'minimum_threshold': 'Minimum threshold cannot be greater than target value.'
                })
        
        return data


class IndicatorListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for indicator listing."""
    
    activity_name = serializers.CharField(source='activity.name')
    project_name = serializers.CharField(source='activity.project.name')
    current_value = serializers.DecimalField(max_digits=10, decimal_places=2)
    is_critical = serializers.BooleanField()
    
    class Meta:
        model = Indicator
        fields = [
            'id',
            'name',
            'type',
            'activity_name',
            'project_name',
            'current_value',
            'target_value',
            'minimum_threshold',
            'unit',
            'is_critical'
        ]


class ActivitySerializer(serializers.ModelSerializer):
    """
    Serializer for Activity with validations and relationships.
    """
    project_name = serializers.CharField(
        source='project.name',
        read_only=True
    )
    indicators = IndicatorListSerializer(many=True, read_only=True)
    total_indicators = serializers.IntegerField(read_only=True)
    critical_indicators = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Activity
        fields = [
            'id',
            'project',
            'project_name',
            'name',
            'description',
            'start_date',
            'end_date',
            'status',
            'completion_percentage',
            'weight',
            'indicators',
            'total_indicators',
            'critical_indicators',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_completion_percentage(self, value):
        """Validate that percentage is in valid range."""
        if not (0 <= value <= 100):
            raise serializers.ValidationError(
                "Completion percentage must be between 0 and 100."
            )
        return value
    
    def validate_weight(self, value):
        """Validate that weight is positive and not exceeding 100."""
        if not (0 < value <= 100):
            raise serializers.ValidationError(
                "Weight must be greater than 0 and not exceed 100."
            )
        return value
    
    def validate(self, data):
        """Cross-field validations."""
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        project = data.get('project')
        
        # Get current values on update if not provided
        if self.instance:
            start_date = start_date or self.instance.start_date
            end_date = end_date or self.instance.end_date
            project = project or self.instance.project
        
        # Validate end_date is after start_date
        if start_date and end_date:
            if end_date <= start_date:
                raise serializers.ValidationError({
                    'end_date': 'End date must be after start date.'
                })
        
        # Validate dates are within project range
        if project and start_date and end_date:
            if start_date < project.start_date:
                raise serializers.ValidationError({
                    'start_date': f'Start date must be after {project.start_date} (project start date).'
                })
            
            if end_date > project.end_date:
                raise serializers.ValidationError({
                    'end_date': f'End date cannot be after {project.end_date} (project end date).'
                })
        
        return data


class ActivityListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for activity listing."""
    
    project_name = serializers.CharField(source='project.name')
    total_indicators = serializers.IntegerField()
    
    class Meta:
        model = Activity
        fields = [
            'id',
            'project_name',
            'name',
            'status',
            'completion_percentage',
            'start_date',
            'end_date',
            'total_indicators'
        ]


class ProjectSerializer(serializers.ModelSerializer):
    """
    Complete serializer for Project with validations and calculated fields.
    """
    manager_name = serializers.SerializerMethodField(read_only=True)
    activities = ActivityListSerializer(many=True, read_only=True)
    
    # Calculated fields
    total_days = serializers.IntegerField(read_only=True)
    elapsed_days = serializers.IntegerField(read_only=True)
    expected_progress = serializers.FloatField(read_only=True)
    actual_progress = serializers.FloatField(read_only=True)
    performance = serializers.FloatField(read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    
    # Statistics
    total_activities = serializers.IntegerField(read_only=True)
    completed_activities = serializers.IntegerField(read_only=True)
    total_indicators = serializers.IntegerField(read_only=True)
    critical_indicators = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Project
        fields = [
            'id',
            'name',
            'description',
            'start_date',
            'end_date',
            'budget',
            'status',
            'manager',
            'manager_name',
            'location',
            'client',
            'total_days',
            'elapsed_days',
            'expected_progress',
            'actual_progress',
            'performance',
            'is_active',
            'activities',
            'total_activities',
            'completed_activities',
            'total_indicators',
            'critical_indicators',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_budget(self, value):
        """Validate that budget is positive."""
        if value <= 0:
            raise serializers.ValidationError(
                "Budget must be greater than zero."
            )
        return value
    
    def validate_name(self, value):
        """Validate that name is not duplicated."""
        # Exclude current project on update
        queryset = Project.objects.filter(name__iexact=value)
        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)
        
        if queryset.exists():
            raise serializers.ValidationError(
                "A project with this name already exists."
            )
        
        return value
    
    def validate(self, data):
        """Cross-field validations."""
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        
        # Get current values on update if not provided
        if self.instance:
            start_date = start_date or self.instance.start_date
            end_date = end_date or self.instance.end_date
        
        if start_date and end_date:
            if end_date <= start_date:
                raise serializers.ValidationError({
                    'end_date': 'End date must be after start date.'
                })
            
            # Validate minimum project duration (at least 7 days)
            days_difference = (end_date - start_date).days
            if days_difference < 7:
                raise serializers.ValidationError({
                    'end_date': 'Project must have a minimum duration of 7 days.'
                })
        
        return data
    
    def get_manager_name(self, obj):
        """Get manager's full name or username as fallback."""
        if obj.manager:
            full_name = obj.manager.get_full_name()
            return full_name if full_name.strip() else obj.manager.username
        return ''


class ProjectListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for project listing."""
    
    manager_name = serializers.SerializerMethodField()
    actual_progress = serializers.SerializerMethodField()
    performance = serializers.SerializerMethodField()
    total_activities = serializers.IntegerField()
    critical_indicators = serializers.IntegerField()
    
    class Meta:
        model = Project
        fields = [
            'id',
            'name',
            'client',
            'status',
            'manager_name',
            'start_date',
            'end_date',
            'budget',
            'actual_progress',
            'performance',
            'total_activities',
            'critical_indicators'
        ]
    
    def get_manager_name(self, obj):
        """Get manager's full name or username as fallback."""
        if obj.manager:
            full_name = obj.manager.get_full_name()
            return full_name if full_name.strip() else obj.manager.username
        return ''
    
    def get_actual_progress(self, obj):
        """Calculate actual progress safely."""
        try:
            # Use the property, converting to float
            return float(obj.actual_progress)
        except (TypeError, ValueError, AttributeError):
            return 0.0
    
    def get_performance(self, obj):
        """Calculate performance safely."""
        try:
            # Use the property, converting to float
            return float(obj.performance)
        except (TypeError, ValueError, AttributeError, ZeroDivisionError):
            return 100.0


class DashboardSummarySerializer(serializers.Serializer):
    """
    Serializer for dashboard summary endpoint.
    
    Returns aggregated system KPIs.
    """
    total_active_projects = serializers.IntegerField(
        help_text="Total active projects"
    )
    average_progress = serializers.FloatField(
        help_text="Average progress of all active projects"
    )
    top_projects = ProjectListSerializer(
        many=True,
        help_text="Top 5 projects by performance"
    )
    critical_indicators = IndicatorListSerializer(
        many=True,
        help_text="Indicators below minimum threshold"
    )
    total_critical_indicators = serializers.IntegerField(
        help_text="Total critical indicators"
    )
    delayed_projects = serializers.IntegerField(
        help_text="Projects with performance below 90%"
    )
    total_active_budget = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        help_text="Sum of active projects budget"
    )