"""
Admin configuration for CODE2K26 Registration System.
"""
from django.contrib import admin
from .models import Event, Registration, Participant


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'max_participants_per_school', 'grade_range', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'code']
    fieldsets = (
        ('Event Information', {
            'fields': ('name', 'code', 'max_participants')
        }),
        ('Grade Requirements', {
            'fields': ('grade_min', 'grade_max')
        }),
        ('Status', {
            'fields': ('is_active', 'created_at', 'updated_at')
        }),
    )
    readonly_fields = ('created_at', 'updated_at')
    
    def grade_range(self, obj):
        return f"Grade {obj.grade_min} - {obj.grade_max}"
    grade_range.short_description = 'Grade Range'
    
    def max_participants_per_school(self, obj):
        return f"{obj.max_participants} per school"
    max_participants_per_school.short_description = 'Max Participants'
    max_participants_per_school.admin_order_field = 'max_participants'


class ParticipantInline(admin.TabularInline):
    model = Participant
    fields = ('event', 'name', 'grade', 'order')
    extra = 0


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ['school_name', 'school_code', 'registration_id', 'teacher_name', 'teacher_mobile', 'created_at']
    list_filter = ['created_at']
    search_fields = ['school_name', 'school_code', 'registration_id', 'school_email', 'teacher_name']
    readonly_fields = ['registration_id', 'school_code', 'created_at', 'updated_at']
    inlines = [ParticipantInline]


