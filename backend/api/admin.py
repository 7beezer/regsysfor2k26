"""
Admin configuration for CODE2K26 Registration System.
"""
from django.contrib import admin
from .models import Event, Registration, Participant


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'max_participants', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'code']


class ParticipantInline(admin.TabularInline):
    model = Participant
    extra = 0


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ['school_name', 'school_code', 'registration_id', 'teacher_name', 'teacher_mobile', 'created_at']
    list_filter = ['created_at']
    search_fields = ['school_name', 'school_code', 'registration_id', 'school_email', 'teacher_name']
    readonly_fields = ['registration_id', 'school_code', 'created_at', 'updated_at']
    inlines = [ParticipantInline]


