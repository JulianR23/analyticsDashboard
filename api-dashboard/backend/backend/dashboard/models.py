"""
Dashboard Analytics System Models for construction projects.

This module contains the core domain entities:
- Project: Construction project with tracking features
- Activity: Specific activities within a project
- Indicator: Tracking metrics for activities
- Report: Historical record of indicator values
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal


class ProjectStatus(models.TextChoices):
    """Available project statuses."""
    PLANNING = 'PLANNING', 'Planning'
    IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
    PAUSED = 'PAUSED', 'Paused'
    COMPLETED = 'COMPLETED', 'Completed'
    CANCELLED = 'CANCELLED', 'Cancelled'


class ActivityStatus(models.TextChoices):
    """Available activity statuses."""
    PENDING = 'PENDING', 'Pending'
    IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
    COMPLETED = 'COMPLETED', 'Completed'
    BLOCKED = 'BLOCKED', 'Blocked'


class IndicatorType(models.TextChoices):
    """Available indicator types."""
    QUALITY = 'QUALITY', 'Quality'
    TIME = 'TIME', 'Time'
    COST = 'COST', 'Cost'
    SAFETY = 'SAFETY', 'Safety'
    PRODUCTIVITY = 'PRODUCTIVITY', 'Productivity'


class IndicatorFrequency(models.TextChoices):
    """Indicator measurement frequency."""
    DAILY = 'DAILY', 'Daily'
    WEEKLY = 'WEEKLY', 'Weekly'
    BIWEEKLY = 'BIWEEKLY', 'Biweekly'
    MONTHLY = 'MONTHLY', 'Monthly'


class BaseModel(models.Model):
    """Base model with audit fields."""
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Project(BaseModel):
    """
    Represents a construction project.
    
    Attributes:
        name: Project name
        description: Detailed description
        start_date: Planned start date
        end_date: Planned end date
        budget: Total project budget
        status: Current project status
        manager: User responsible for the project
        location: Physical location
        client: Client name
    """
    name = models.CharField(
        max_length=200,
        db_index=True,
        help_text="Unique project name"
    )
    description = models.TextField(
        blank=True,
        help_text="Detailed project description"
    )
    start_date = models.DateField(
        help_text="Project start date"
    )
    end_date = models.DateField(
        help_text="Estimated completion date"
    )
    budget = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        help_text="Total budget in COP"
    )
    status = models.CharField(
        max_length=20,
        choices=ProjectStatus.choices,
        default=ProjectStatus.PLANNING,
        db_index=True,
        help_text="Current project status"
    )
    manager = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='managed_projects',
        help_text="Project manager"
    )
    location = models.CharField(
        max_length=255,
        blank=True,
        help_text="Physical project location"
    )
    client = models.CharField(
        max_length=200,
        help_text="Client name"
    )

    class Meta:
        db_table = 'projects'
        verbose_name = 'Project'
        verbose_name_plural = 'Projects'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'start_date']),
            models.Index(fields=['manager', 'status']),
        ]

    def __str__(self):
        return f"{self.name} - {self.get_status_display()}"

    def clean(self):
        """Model-level validations."""
        from django.core.exceptions import ValidationError
        
        if self.end_date <= self.start_date:
            raise ValidationError({
                'end_date': 'End date must be after start date.'
            })

    @property
    def total_days(self) -> int:
        """Calculate total project duration in days."""
        return (self.end_date - self.start_date).days

    @property
    def elapsed_days(self) -> int:
        """Calculate elapsed days since project start."""
        if timezone.now().date() < self.start_date:
            return 0
        if timezone.now().date() > self.end_date:
            return self.total_days
        return (timezone.now().date() - self.start_date).days

    @property
    def expected_progress(self) -> float:
        """Calculate expected progress based on elapsed time."""
        if self.total_days == 0:
            return 0.0
        return (self.elapsed_days / self.total_days) * 100

    @property
    def actual_progress(self) -> float:
        """Calculate actual progress based on activities."""
        activities = self.activities.all()
        if not activities.exists():
            return 0.0
        
        total_weight = sum(float(activity.weight) for activity in activities)
        if total_weight == 0:
            return 0.0
        
        weighted_progress = sum(
            float(activity.completion_percentage) * float(activity.weight)
            for activity in activities
        )
        return weighted_progress / total_weight

    @property
    def performance(self) -> float:
        """
        Calculate project performance.
        > 100: Ahead of schedule
        = 100: On schedule
        < 100: Behind schedule
        """
        if self.expected_progress == 0:
            return 100.0
        return (self.actual_progress / self.expected_progress) * 100

    @property
    def is_active(self) -> bool:
        """Check if project is active."""
        return self.status in [
            ProjectStatus.PLANNING,
            ProjectStatus.IN_PROGRESS
        ]


class Activity(BaseModel):
    """
    Represents an activity within a project.
    
    Attributes:
        project: Parent project
        name: Activity name
        description: Detailed description
        start_date: Start date
        end_date: End date
        status: Current status
        completion_percentage: Completion percentage (0-100)
        weight: Activity weight in project (0-100)
    """
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='activities',
        help_text="Parent project"
    )
    name = models.CharField(
        max_length=200,
        db_index=True,
        help_text="Activity name"
    )
    description = models.TextField(
        blank=True,
        help_text="Detailed activity description"
    )
    start_date = models.DateField(
        help_text="Activity start date"
    )
    end_date = models.DateField(
        help_text="Activity end date"
    )
    status = models.CharField(
        max_length=20,
        choices=ActivityStatus.choices,
        default=ActivityStatus.PENDING,
        db_index=True,
        help_text="Current activity status"
    )
    completion_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[
            MinValueValidator(Decimal('0.00')),
            MaxValueValidator(Decimal('100.00'))
        ],
        help_text="Activity completion percentage"
    )
    weight = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('1.00'),
        validators=[
            MinValueValidator(Decimal('0.01')),
            MaxValueValidator(Decimal('100.00'))
        ],
        help_text="Activity weight in project"
    )

    class Meta:
        db_table = 'activities'
        verbose_name = 'Activity'
        verbose_name_plural = 'Activities'
        ordering = ['project', 'start_date']
        indexes = [
            models.Index(fields=['project', 'status']),
            models.Index(fields=['status', 'end_date']),
        ]

    def __str__(self):
        return f"{self.project.name} - {self.name}"

    def clean(self):
        """Model-level validations."""
        from django.core.exceptions import ValidationError
        
        if self.end_date <= self.start_date:
            raise ValidationError({
                'end_date': 'End date must be after start date.'
            })
        
        # Validate dates are within project range
        if hasattr(self, 'project'):
            if self.start_date < self.project.start_date:
                raise ValidationError({
                    'start_date': 'Start date cannot be before project start date.'
                })
            if self.end_date > self.project.end_date:
                raise ValidationError({
                    'end_date': 'End date cannot be after project end date.'
                })


class Indicator(BaseModel):
    """
    Represents a tracking indicator for an activity.
    
    Attributes:
        activity: Parent activity
        name: Indicator name
        type: Indicator type (quality, time, cost, etc.)
        description: Indicator description
        target_value: Target value for the indicator
        minimum_threshold: Minimum acceptable value (critical if below)
        unit: Measurement unit
        frequency: Measurement frequency
    """
    activity = models.ForeignKey(
        Activity,
        on_delete=models.CASCADE,
        related_name='indicators',
        help_text="Parent activity"
    )
    name = models.CharField(
        max_length=200,
        db_index=True,
        help_text="Indicator name"
    )
    type = models.CharField(
        max_length=20,
        choices=IndicatorType.choices,
        db_index=True,
        help_text="Indicator type"
    )
    description = models.TextField(
        blank=True,
        help_text="Indicator description"
    )
    target_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Target value for the indicator"
    )
    minimum_threshold = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Minimum acceptable value"
    )
    unit = models.CharField(
        max_length=50,
        help_text="Measurement unit (%, days, COP, etc.)"
    )
    frequency = models.CharField(
        max_length=20,
        choices=IndicatorFrequency.choices,
        help_text="Measurement frequency"
    )

    class Meta:
        db_table = 'indicators'
        verbose_name = 'Indicator'
        verbose_name_plural = 'Indicators'
        ordering = ['activity', 'type', 'name']
        indexes = [
            models.Index(fields=['activity', 'type']),
            models.Index(fields=['type', 'created_at']),
        ]

    def __str__(self):
        return f"{self.activity.project.name} - {self.name}"

    def clean(self):
        """Model-level validations."""
        from django.core.exceptions import ValidationError
        
        if self.minimum_threshold > self.target_value:
            raise ValidationError({
                'minimum_threshold': 'Minimum threshold cannot be greater than target value.'
            })

    @property
    def current_value(self) -> Decimal:
        """Get the latest reported value for the indicator."""
        latest_report = self.reports.order_by('-date').first()
        if latest_report:
            return latest_report.value
        return Decimal('0.00')

    @property
    def is_critical(self) -> bool:
        """Determine if the indicator is in critical status."""
        return self.current_value < self.minimum_threshold

    @property
    def achievement_percentage(self) -> float:
        """Calculate achievement percentage relative to target."""
        if self.target_value == 0:
            return 0.0
        return float((self.current_value / self.target_value) * 100)


class Report(BaseModel):
    """
    Represents a value report for an indicator at a specific time.
    
    Attributes:
        indicator: Parent indicator
        date: Report date
        value: Recorded value
        observations: Additional comments
        user: User who created the report
    """
    indicator = models.ForeignKey(
        Indicator,
        on_delete=models.CASCADE,
        related_name='reports',
        help_text="Parent indicator"
    )
    date = models.DateField(
        default=timezone.now,
        db_index=True,
        help_text="Report date"
    )
    value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Indicator value at this date"
    )
    observations = models.TextField(
        blank=True,
        help_text="Observations or comments about the report"
    )
    user = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='created_reports',
        help_text="User who created the report"
    )

    class Meta:
        db_table = 'reports'
        verbose_name = 'Report'
        verbose_name_plural = 'Reports'
        ordering = ['-date', '-created_at']
        indexes = [
            models.Index(fields=['indicator', '-date']),
            models.Index(fields=['date', 'user']),
        ]
        unique_together = [['indicator', 'date']]

    def __str__(self):
        return f"{self.indicator.name} - {self.date}"

    def clean(self):
        """Model-level validations."""
        from django.core.exceptions import ValidationError
        
        # Validate date is not in the future
        if self.date > timezone.now().date():
            raise ValidationError({
                'date': 'Cannot create a report with a future date.'
            })
        
        # Validate date is within activity range
        if hasattr(self, 'indicator'):
            activity = self.indicator.activity
            if self.date < activity.start_date:
                raise ValidationError({
                    'date': 'Date cannot be before activity start date.'
                })