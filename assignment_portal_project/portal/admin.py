from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import UserProfile, Department, Subject, Assignment, Submission

class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'
    filter_horizontal = ['subjects']

class CustomUserAdmin(UserAdmin):
    inlines = [UserProfileInline]
    list_display = ['username', 'email', 'first_name', 'last_name', 'get_role', 'get_department']
    
    def get_role(self, obj):
        try:
            return obj.userprofile.role
        except UserProfile.DoesNotExist:
            return "No role"
    get_role.short_description = 'Role'
    
    def get_department(self, obj):
        try:
            return obj.userprofile.department
        except UserProfile.DoesNotExist:
            return "No department"
    get_department.short_description = 'Department'

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'code']
    search_fields = ['name', 'code']
    ordering = ['name']

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'department']
    list_filter = ['department']
    search_fields = ['name', 'code']
    ordering = ['name']

@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ['title', 'subject', 'teacher', 'created_at', 'deadline', 'total_marks']
    list_filter = ['subject__department', 'subject', 'teacher']
    search_fields = ['title', 'description']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at']

@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ['assignment', 'student', 'submitted_at', 'grade', 'is_late', 'graded_at']
    list_filter = ['assignment', 'is_late', 'assignment__subject__department']
    search_fields = ['assignment__title', 'student__user__username', 'student__user__first_name', 'student__user__last_name']
    readonly_fields = ['submitted_at', 'is_late']
    date_hierarchy = 'submitted_at'

# Unregister the default User admin and register with custom admin
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)