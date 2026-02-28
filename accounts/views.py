# accounts/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse
import json
from .models import CustomUser, ClassTimetable, Notification, AttendanceDoc, Assignment, AssignmentSubmission


def welcome_page(request):
    return render(request, 'accounts/welcome.html')


def login_view(request):
    if request.method == "POST":
        reg_no = request.POST.get("registernumber")
        password = request.POST.get("password")

        user = authenticate(request, username=reg_no, password=password)

        if user is not None:
            login(request, user)
            if user.role == "student":
                return redirect("student_dashboard")
            elif user.role == "teacher":
                return redirect("teacher_dashboard")
            elif user.role == "hod":
                return redirect("hod_dashboard")
            else:
                messages.error(request, "Role not assigned")
        else:
            messages.error(request, "Invalid Register Number or Password")

    return render(request, "accounts/login.html")


def logout_view(request):
    logout(request)
    return redirect('login')


def signup_role(request):
    return render(request, 'accounts/signup_role.html')


def signup_student(request):
    if request.method == "POST":
        full_name = request.POST['full_name']
        reg_no = request.POST['reg_no']
        email = request.POST['email']
        password = request.POST['password']
        confirm = request.POST['confirm']
        student_class = request.POST.get('student_class')

        if password != confirm:
            messages.error(request, "Passwords do not match!")
            return redirect('signup_student')

        if CustomUser.objects.filter(username=reg_no).exists():
            messages.error(request, "Register number already exists!")
            return redirect('signup_student')

        user = CustomUser.objects.create_user(
            username=reg_no,
            first_name=full_name,
            email=email,
            password=password,
            role='student',
            reg_no=reg_no,
            student_class=student_class
        )
        login(request, user)
        return redirect('student_dashboard')

    return render(request, 'accounts/signup_student.html')


def signup_teacher(request):
    if request.method == "POST":
        full_name = request.POST['full_name']
        staff_id = request.POST['staff_id']
        email = request.POST['email']
        password = request.POST['password']
        confirm = request.POST['confirm']
        subject = request.POST.get('subject')

        if password != confirm:
            messages.error(request, "Passwords do not match!")
            return redirect('signup_teacher')

        if CustomUser.objects.filter(username=staff_id).exists():
            messages.error(request, "Staff ID already exists!")
            return redirect('signup_teacher')

        user = CustomUser.objects.create_user(
            username=staff_id,
            first_name=full_name,
            email=email,
            password=password,
            role='teacher',
            staff_id=staff_id,
            teacher_subject=subject
        )
        login(request, user)
        messages.success(request, "Teacher account created!")
        return redirect('teacher_dashboard')

    return render(request, 'accounts/signup_teacher.html')


def signup_hod(request):
    if request.method == "POST":
        full_name = request.POST['full_name']
        hod_id = request.POST['hod_id']
        email = request.POST['email']
        password = request.POST['password']
        confirm = request.POST['confirm']

        if password != confirm:
            messages.error(request, "Passwords do not match!")
            return redirect('signup_hod')

        if CustomUser.objects.filter(username=hod_id).exists():
            messages.error(request, "HOD ID already exists!")
            return redirect('signup_hod')

        user = CustomUser.objects.create_user(
            username=hod_id,
            first_name=full_name,
            email=email,
            password=password,
            role='hod',
            staff_id=hod_id
        )
        login(request, user)
        messages.success(request, "HOD account created!")
        return redirect('hod_dashboard')

    return render(request, 'accounts/signup_hod.html')


@login_required(login_url="login")
def student_dashboard(request):
    timetable = None
    attendance_docs = None
    assignments = None
    submissions = None
    if request.user.student_class:
        timetable = ClassTimetable.objects.filter(class_name=request.user.student_class)
        attendance_docs = AttendanceDoc.objects.filter(student_class=request.user.student_class).order_by('-uploaded_at')
        assignments = Assignment.objects.filter(student_class=request.user.student_class).order_by('-created_at')
        submissions = AssignmentSubmission.objects.filter(student=request.user)
        
    # Get IDs of assignments already submitted
    submitted_assignment_ids = submissions.values_list('assignment_id', flat=True) if submissions else []
        
    return render(request, "accounts/student_dashboard.html", {
        "user": request.user, 
        "timetable": timetable,
        "attendance_docs": attendance_docs,
        "assignments": assignments,
        "submitted_assignment_ids": submitted_assignment_ids
    })


@login_required(login_url="login")
def teacher_dashboard(request):
    notifications = Notification.objects.filter(receiver=request.user).order_by('-created_at')
    timetable = ClassTimetable.objects.all()
    attendance_docs = AttendanceDoc.objects.filter(teacher=request.user).order_by('-uploaded_at')
    
    # Assignments created by this teacher
    assignments = Assignment.objects.filter(teacher=request.user).order_by('-created_at')
    # Submissions to assignments created by this teacher
    submissions = AssignmentSubmission.objects.filter(assignment__teacher=request.user).order_by('-submitted_at')
    
    return render(request, "accounts/teacher_dashboard.html", {
        "user": request.user,
        "notifications": notifications,
        "timetable": timetable,
        "attendance_docs": attendance_docs,
        "assignments": assignments,
        "submissions": submissions
    })


@login_required(login_url="login")
def hod_dashboard(request):
    timetable = ClassTimetable.objects.all()
    notifications = Notification.objects.filter(sender=request.user).order_by('-created_at')
    attendance_docs = AttendanceDoc.objects.all().order_by('-uploaded_at')
    return render(request, 'accounts/hod_dashboard.html', {
        "timetable": timetable,
        "notifications": notifications,
        "attendance_docs": attendance_docs
    })


@login_required(login_url="login")
def send_hod_notification(request):
    if request.method == "POST":
        message = request.POST.get("message")
        teacher_id = request.POST.get("teacher_id")

        if teacher_id == "all":
            teachers = CustomUser.objects.filter(role="teacher")
            for teacher in teachers:
                Notification.objects.create(
                    sender=request.user,
                    receiver=teacher,
                    message=message
                )
        else:
            teacher = CustomUser.objects.get(id=teacher_id)
            Notification.objects.create(
                sender=request.user,
                receiver=teacher,
                message=message
            )

        messages.success(request, "Notification sent successfully!")
        return redirect("hod_dashboard")

    teachers = CustomUser.objects.filter(role="teacher")
    return render(request, "accounts/hod_send_notification.html", {"teachers": teachers})


@login_required(login_url="login")
def hod_timetable_save(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            class_name = data.get("class_name")
            timetable = data.get("timetable", {})
            
            for day, periods in timetable.items():
                obj, created = ClassTimetable.objects.get_or_create(
                    class_name=class_name,
                    day=day
                )
                obj.period1 = periods.get("1", "") or periods.get(1, "")
                obj.period2 = periods.get("2", "") or periods.get(2, "")
                obj.period3 = periods.get("3", "") or periods.get(3, "")
                obj.period4 = periods.get("4", "") or periods.get(4, "")
                obj.period5 = periods.get("5", "") or periods.get(5, "")
                obj.period6 = periods.get("6", "") or periods.get(6, "")
                obj.save()
            return JsonResponse({"status": "success"})
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)})
@login_required(login_url="login")
def upload_attendance_doc(request):
    if request.method == "POST":
        student_class = request.POST.get("student_class")
        subject = request.POST.get("subject")
        date = request.POST.get("date")
        document = request.FILES.get("document")

        if student_class and subject and date and document:
            AttendanceDoc.objects.create(
                teacher=request.user,
                student_class=student_class,
                subject=subject,
                date=date,
                document=document
            )
            messages.success(request, "Attendance document uploaded successfully!")
        else:
            messages.error(request, "Please fill all fields and upload a document.")
            
    return redirect("teacher_dashboard")


@login_required(login_url="login")
def upload_assignment(request):
    if request.method == "POST":
        student_class = request.POST.get("student_class")
        subject = request.POST.get("subject")
        title = request.POST.get("title")
        due_date = request.POST.get("due_date")
        question_doc = request.FILES.get("question_doc")

        if student_class and subject and title and due_date and question_doc:
            Assignment.objects.create(
                teacher=request.user,
                student_class=student_class,
                subject=subject,
                title=title,
                due_date=due_date,
                question_doc=question_doc
            )
            messages.success(request, "Assignment uploaded successfully!")
        else:
            messages.error(request, "Please fill all fields and upload a question document.")
            
    return redirect("teacher_dashboard")


@login_required(login_url="login")
def submit_assignment(request):
    if request.method == "POST":
        assignment_id = request.POST.get("assignment_id")
        submission_doc = request.FILES.get("submission_doc")

        try:
            assignment = Assignment.objects.get(id=assignment_id)
            if submission_doc:
                AssignmentSubmission.objects.create(
                    assignment=assignment,
                    student=request.user,
                    submission_doc=submission_doc
                )
                messages.success(request, "Assignment submitted successfully!")
            else:
                messages.error(request, "Please upload your submission document.")
        except Assignment.DoesNotExist:
            messages.error(request, "Assignment not found.")

    return redirect("student_dashboard")
