from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    CustomUser, ClassTimetable, Notification, AttendanceDoc, 
    Assignment, AssignmentSubmission, LeaveRequest, SubstituteTimetable,
    HODAttendanceDoc, StudentUser, TeacherUser, HODUser
)

class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ('username', 'first_name', 'role', 'department', 'teacher_subject', 'is_active')
    list_filter = ('role', 'department', 'is_staff', 'is_active')
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'email')}),
        ('Role & IDs', {'fields': ('role', 'department', 'teacher_subject', 'reg_no', 'staff_id', 'student_class')}),
        ('Permissions', {'fields': ('is_staff', 'is_active', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'role', 'department', 'teacher_subject', 'reg_no', 'staff_id', 'student_class', 'first_name', 'last_name', 'email', 'password1', 'password2', 'is_staff', 'is_active')}
        ),
    )
    search_fields = ('username', 'email', 'first_name', 'last_name')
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
    list_filter = ('student_class', 'due_date', 'teacher', 'subject')
    search_fields = ('title', 'subject', 'student_class')

class AssignmentSubmissionAdmin(admin.ModelAdmin):
    list_display = ('assignment', 'student', 'submitted_at')
    list_filter = ('submitted_at',)
    search_fields = ('student__username', 'student__first_name', 'assignment__title')

class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = ('teacher', 'leave_date', 'status', 'created_at')
    list_filter = ('status', 'leave_date')
    search_fields = ('teacher__username', 'teacher__first_name', 'message')

class SubstituteTimetableAdmin(admin.ModelAdmin):
    list_display = ('date', 'original_timetable', 'period_number', 'substitute_teacher')
    list_filter = ('date', 'period_number')
    search_fields = ('substitute_teacher__username', 'substitute_teacher__first_name', 'original_timetable__class_name')

# Proxy Model Admins
class StudentUserAdmin(CustomUserAdmin):
    list_display = ('username', 'first_name', 'last_name', 'email', 'student_class', 'is_active')
    list_filter = ('student_class', 'is_active')

class TeacherUserAdmin(CustomUserAdmin):
    list_display = ('username', 'first_name', 'last_name', 'email', 'department', 'teacher_subject', 'is_active')
    list_filter = ('department', 'is_active')

class HODUserAdmin(CustomUserAdmin):
    list_display = ('username', 'first_name', 'last_name', 'email', 'department', 'is_active')
    list_filter = ('department', 'is_active')

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(ClassTimetable, ClassTimetableAdmin)
admin.site.register(Notification, NotificationAdmin)
admin.site.register(AttendanceDoc, AttendanceDocAdmin)
admin.site.register(Assignment, AssignmentAdmin)
admin.site.register(AssignmentSubmission, AssignmentSubmissionAdmin)
admin.site.register(LeaveRequest, LeaveRequestAdmin)
admin.site.register(SubstituteTimetable, SubstituteTimetableAdmin)

class HODAttendanceDocAdmin(admin.ModelAdmin):
    list_display = ('title', 'student_class', 'doc_type', 'hod', 'uploaded_at')
    list_filter = ('doc_type', 'student_class')
    search_fields = ('title', 'hod__username', 'student_class')

admin.site.register(HODAttendanceDoc, HODAttendanceDocAdmin)

admin.site.register(StudentUser, StudentUserAdmin)
admin.site.register(TeacherUser, TeacherUserAdmin)
admin.site.register(HODUser, HODUserAdmin)
