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


# Custom user model
class CustomUser(AbstractUser):
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, null=True, blank=True)
    reg_no = models.CharField(max_length=20, unique=True, null=True, blank=True)
    staff_id = models.CharField(max_length=20, unique=True, null=True, blank=True)
    student_class = models.CharField(max_length=10, choices=CLASS_CHOICES, null=True, blank=True)
    teacher_subject = models.CharField(max_length=50, choices=SUBJECT_CHOICES, null=True, blank=True)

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
