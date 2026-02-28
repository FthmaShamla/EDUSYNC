from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, ClassTimetable, Notification, AttendanceDoc, Assignment, AssignmentSubmission

class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ('username', 'email', 'first_name', 'role', 'is_staff', 'is_active')
    list_filter = ('role', 'is_staff', 'is_active')
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'email')}),
        ('Role & IDs', {'fields': ('role', 'reg_no', 'staff_id')}),
        ('Permissions', {'fields': ('is_staff', 'is_active', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'role', 'reg_no', 'staff_id', 'first_name', 'email', 'password1', 'password2', 'is_staff', 'is_active')}
        ),
    )
    search_fields = ('username', 'email', 'first_name')
    ordering = ('username',)

class ClassTimetableAdmin(admin.ModelAdmin):
    list_display = ('class_name', 'day', 'period1', 'period2', 'period3')
    list_filter = ('class_name', 'day')
    search_fields = ('class_name',)

class NotificationAdmin(admin.ModelAdmin):
    list_display = ('sender', 'receiver', 'created_at', 'message')
    search_fields = ('sender__username', 'receiver__username', 'message')
    list_filter = ('created_at',)

class AttendanceDocAdmin(admin.ModelAdmin):
    list_display = ('subject', 'student_class', 'teacher', 'date', 'uploaded_at')
    list_filter = ('student_class', 'date', 'teacher')
    search_fields = ('subject', 'student_class', 'teacher__first_name', 'teacher__username')

class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'subject', 'student_class', 'teacher', 'due_date', 'created_at')
    list_filter = ('student_class', 'due_date', 'teacher')
    search_fields = ('title', 'subject', 'student_class')

class AssignmentSubmissionAdmin(admin.ModelAdmin):
    list_display = ('assignment', 'student', 'submitted_at')
    list_filter = ('submitted_at',)
    search_fields = ('student__username', 'student__first_name', 'assignment__title')

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(ClassTimetable, ClassTimetableAdmin)
admin.site.register(Notification, NotificationAdmin)
admin.site.register(AttendanceDoc, AttendanceDocAdmin)
admin.site.register(Assignment, AssignmentAdmin)
admin.site.register(AssignmentSubmission, AssignmentSubmissionAdmin)
