# accounts/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models

# Choices for user role and classes
ROLE_CHOICES = (
    ('student', 'Student'),
    ('teacher', 'Teacher'),
    ('hod', 'HOD'),
)

CLASS_CHOICES = [
    ('CPS1', 'CPS1'),
    ('CPS2', 'CPS2'),
    ('CPS3', 'CPS3'),
    ('CPS4', 'CPS4'),
    ('CPS5', 'CPS5'),
    ('CPS6', 'CPS6'),
]

SUBJECT_CHOICES = [
    ('Maths', 'Maths'),
    ('Physics', 'Physics'),
    ('Chemistry', 'Chemistry'),
    ('English', 'English'),
    ('IIT', 'IIT'),
    ('PSP', 'PSP'),
    ('PIC', 'PIC'),
    ('CO', 'CO'),
    ('CCN', 'CCN'),
    ('OOP', 'OOP'),
]

DAYS_OF_WEEK = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]


DEPARTMENT_CHOICES = [
    ('Computer Engineering', 'Computer Engineering'),
    ('Mechanical Engineering', 'Mechanical Engineering'),
    ('Civil Engineering', 'Civil Engineering'),
]

# Custom user model
class CustomUser(AbstractUser):
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, null=True, blank=True)
    reg_no = models.CharField(max_length=20, unique=True, null=True, blank=True)
    staff_id = models.CharField(max_length=20, unique=True, null=True, blank=True)
    student_class = models.CharField(max_length=10, choices=CLASS_CHOICES, null=True, blank=True)
    teacher_subject = models.CharField(max_length=255, null=True, blank=True)
    department = models.CharField(max_length=50, choices=DEPARTMENT_CHOICES, null=True, blank=True)
    profile_photo = models.ImageField(upload_to='profile_photos/', null=True, blank=True)
    phone_number = models.CharField(max_length=15, null=True, blank=True)

    def __str__(self):
        return self.username


# Timetable model (5 days, 6 periods)
class ClassTimetable(models.Model):
    class_name = models.CharField(max_length=10, choices=CLASS_CHOICES)
    day = models.CharField(max_length=10, choices=[(d, d) for d in DAYS_OF_WEEK])
    period1 = models.CharField(max_length=50, blank=True)
    period2 = models.CharField(max_length=50, blank=True)
    period3 = models.CharField(max_length=50, blank=True)
    period4 = models.CharField(max_length=50, blank=True)
    period5 = models.CharField(max_length=50, blank=True)
    period6 = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return f"{self.class_name} - {self.day}"


# Notification model (HOD → Teachers, etc.)
class Notification(models.Model):
    sender = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, related_name="sent_notifications"
    )
    receiver = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, related_name="received_notifications"
    )
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"From {self.sender.username} to {self.receiver.username}"


# Attendance Document Model
class AttendanceDoc(models.Model):
    teacher = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='attendance_docs')
    student_class = models.CharField(max_length=10, choices=CLASS_CHOICES)
    subject = models.CharField(max_length=100)
    date = models.DateField()
    document = models.FileField(upload_to='attendance_docs/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.subject} - {self.student_class} ({self.date})"


# Assignment Model
class Assignment(models.Model):
    teacher = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='assignments')
    student_class = models.CharField(max_length=10, choices=CLASS_CHOICES)
    subject = models.CharField(max_length=100)
    title = models.CharField(max_length=200)
    question_doc = models.FileField(upload_to='assignments/')
    due_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.student_class}"


# Assignment Submission Model
class AssignmentSubmission(models.Model):
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='submissions')
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='submissions')
    submission_doc = models.FileField(upload_to='submissions/')
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.username} - {self.assignment.title}"


# Leave Request Model
class LeaveRequest(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Auto-Scheduled', 'Auto-Scheduled'),
        ('Rejected', 'Rejected')
    ]
    teacher = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='leave_requests')
    leave_date = models.DateField()
    message = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.teacher.username} - {self.leave_date} ({self.status})"


# Substitute Timetable Model
class SubstituteTimetable(models.Model):
    original_timetable = models.ForeignKey(ClassTimetable, on_delete=models.CASCADE, related_name='substitutions')
    date = models.DateField()
    absent_teacher = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='absences', null=True, blank=True)
    substitute_teacher = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='substitute_duties')
    period_number = models.IntegerField()  # 1 to 6
    
    def __str__(self):
        # Note: ClassTimetable does not have a 'teacher' attribute directly.
        # The original __str__ was: f"Substitute for {self.original_timetable.class_name} on {self.date} Period {self.period_number}"
        # The requested __str__ was: f"{self.date} - P{self.period_number} - {self.substitute_teacher.username} subbing for {self.original_timetable.teacher.username}"
        # To avoid AttributeError, we'll use the class name from the original timetable.
        return f"{self.date} - P{self.period_number} - {self.substitute_teacher.username} subbing for {self.original_timetable.class_name}"

# HOD Consolidated Attendance Document Model
class HODAttendanceDoc(models.Model):
    DOC_TYPE_CHOICES = [
        ('Monthly', 'Monthwise'),
        ('Semester', 'Semester Final'),
    ]
    hod = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='hod_attendance_docs')
    student_class = models.CharField(max_length=10, choices=CLASS_CHOICES)
    doc_type = models.CharField(max_length=20, choices=DOC_TYPE_CHOICES)
    title = models.CharField(max_length=100, help_text="e.g. August 2026 or 5th Semester Final")
    document = models.FileField(upload_to='hod_attendance_docs/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student_class} - {self.get_doc_type_display()} - {self.title}"


# PROXY MODELS FOR SEPARATE ADMIN VIEWS

from django.contrib.auth.models import UserManager

class StudentManager(UserManager):
    def get_queryset(self):
        return super().get_queryset().filter(role='student')

class TeacherManager(UserManager):
    def get_queryset(self):
        return super().get_queryset().filter(role='teacher')

class HODManager(UserManager):
    def get_queryset(self):
        return super().get_queryset().filter(role='hod')

class StudentUser(CustomUser):
    objects = StudentManager()
    class Meta:
        proxy = True
        verbose_name = "Student"
        verbose_name_plural = "Students"

class TeacherUser(CustomUser):
    objects = TeacherManager()
    class Meta:
        proxy = True
        verbose_name = "Teacher"
        verbose_name_plural = "Teachers"

class HODUser(CustomUser):
    objects = HODManager()
    class Meta:
        proxy = True
        verbose_name = "HOD"
        verbose_name_plural = "HODs"

# Marks Document Model
class MarksDocument(models.Model):
    DOC_TYPE_CHOICES = [
        ('Series Test', 'Series Test'),
        ('Assignment', 'Assignment')
    ]
    teacher = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='marks_docs')
    student_class = models.CharField(max_length=10, choices=CLASS_CHOICES)
    subject = models.CharField(max_length=100)
    doc_type = models.CharField(max_length=20, choices=DOC_TYPE_CHOICES)
    title = models.CharField(max_length=200, help_text="e.g., First Series Test Marks")
    document = models.FileField(upload_to='marks_docs/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.student_class} ({self.doc_type})"
