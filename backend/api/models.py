"""
Models for CODE2K26 Registration System.
"""
from django.db import models
from django.core.validators import EmailValidator, RegexValidator, MinValueValidator, MaxValueValidator
from utils.id_generator import generate_registration_id
from utils.code_generator import generate_school_code


class Event(models.Model):
    """Configurable events with participant limits and grade requirements."""
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=50, unique=True)
    max_participants = models.PositiveIntegerField(default=1)
    grade_min = models.PositiveIntegerField(default=1, help_text="Minimum grade (1-12)")
    grade_max = models.PositiveIntegerField(default=12, help_text="Maximum grade (1-12)")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        indexes = [
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f"{self.name} ({self.code})"


class Registration(models.Model):
    """Main registration record."""
    registration_id = models.CharField(max_length=36, unique=True, db_index=True)
    school_code = models.CharField(max_length=10, unique=True, db_index=True)
    school_name = models.CharField(max_length=200)
    school_email = models.EmailField(max_length=200, db_index=True, validators=[EmailValidator()], verbose_name='Teacher In-Charge Email')
    teacher_name = models.CharField(max_length=100)
    teacher_mobile = models.CharField(
        max_length=15,
        validators=[RegexValidator(
            regex=r'^\+?1?\d{9,15}$',
            message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
        )]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['registration_id']),
            models.Index(fields=['school_code']),
            models.Index(fields=['school_email']),
            models.Index(fields=['-created_at']),
        ]

    def save(self, *args, **kwargs):
        if not self.registration_id:
            self.registration_id = generate_registration_id()
        if not self.school_code:
            self.school_code = generate_school_code(Registration)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.school_name} ({self.school_code}) - {self.registration_id}"


class Participant(models.Model):
    """Event participants with grade information."""
    registration = models.ForeignKey(Registration, on_delete=models.CASCADE, related_name='participants')
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='participants')
    name = models.CharField(max_length=100)
    grade = models.PositiveIntegerField(
        default=6,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(12)
        ],
        help_text="Grade of the participant (1-12)"
    )
    order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ['event', 'order']
        unique_together = [['registration', 'event', 'order']]
        indexes = [
            models.Index(fields=['registration', 'event']),
        ]

    def __str__(self):
        return f"{self.name} (Grade {self.grade}) - {self.event.name}"


