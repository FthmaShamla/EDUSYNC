# accounts/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse
import json
from .models import CustomUser, ClassTimetable, Notification, AttendanceDoc, Assignment, AssignmentSubmission
from .timetable_generator import TimetableGenerator, ODD_SEMESTER_SUBJECTS, EVEN_SEMESTER_SUBJECTS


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
        department = request.POST.get('department')
        verification_key = request.POST.get('verification_key')

        if verification_key != "CE-STUDENT":
            messages.error(request, "Invalid Department Auth Key! You are not authorized as a Computer Engineering student.")
            return redirect('signup_student')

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
            student_class=student_class,
            department=department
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
        department = request.POST.get('department')
        subjects = request.POST.getlist('subject')
        
        if not subjects:
            messages.error(request, "Please select at least one subject!")
            return redirect('signup_teacher')
            
        subject_str = ", ".join(subjects)

        if password != confirm:
            messages.error(request, "Passwords do not match!")
            return redirect('signup_teacher')

        # Check if any selected subject is already assigned to another teacher
        all_teachers = CustomUser.objects.filter(role="teacher")
        for t in all_teachers:
            if not t.teacher_subject:
                continue
            assigned_subs = [s.strip() for s in t.teacher_subject.split(",")]
            for sub in subjects:
                if sub in assigned_subs:
                    messages.error(request, f"Subject '{sub}' is already assigned to {t.username}!")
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
            teacher_subject=subject_str,
            department=department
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
        department = request.POST.get('department')

        if password != confirm:
            messages.error(request, "Passwords do not match!")
            return redirect('signup_hod')

        if CustomUser.objects.filter(role="hod", department=department).exists():
            messages.error(request, f"An HOD for {department} already exists!")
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
            staff_id=hod_id,
            department=department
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
    student_subjects = []
    submitted_assignment_ids = []
    notifications = Notification.objects.filter(receiver=request.user).order_by('-created_at')

    if request.user.student_class:
        from .timetable_generator import ODD_SEMESTER_SUBJECTS, EVEN_SEMESTER_SUBJECTS
        
        # Build the exact curriculum subjects this student takes based on their semester class
        for s_info in ODD_SEMESTER_SUBJECTS.get(request.user.student_class, []):
            student_subjects.append(s_info[0])
        for s_info in EVEN_SEMESTER_SUBJECTS.get(request.user.student_class, []):
            student_subjects.append(s_info[0])
            
        timetable = ClassTimetable.objects.filter(class_name=request.user.student_class)
        attendance_docs = AttendanceDoc.objects.filter(student_class=request.user.student_class).order_by('-uploaded_at')
        assignments = Assignment.objects.filter(student_class=request.user.student_class).order_by('-created_at')
        submissions = AssignmentSubmission.objects.filter(student=request.user)
        
        # Get IDs of assignments already submitted
        submitted_assignment_ids = submissions.values_list('assignment_id', flat=True) if submissions else []
        
        # Fetch substitutions for the student's class timeframe
        from .models import SubstituteTimetable, HODAttendanceDoc
        from datetime import date
        subs_today = SubstituteTimetable.objects.filter(date=date.today(), original_timetable__class_name=request.user.student_class)
        hod_attendance_docs = HODAttendanceDoc.objects.filter(student_class=request.user.student_class).order_by('-uploaded_at')
    else:
        subs_today = []
        hod_attendance_docs = []
        
    return render(request, "accounts/student_dashboard.html", {
        "user": request.user, 
        "user_class": request.user.student_class,
        "student_subjects": student_subjects,
        "timetable": timetable,
        "subs_today": subs_today,
        "attendance_docs": attendance_docs,
        "hod_attendance_docs": hod_attendance_docs,
        "assignments": assignments,
        "submitted_assignment_ids": submitted_assignment_ids,
        "notifications": notifications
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
    
    # Leave requests for this teacher
    from .models import LeaveRequest, SubstituteTimetable
    from datetime import date
    leave_requests = LeaveRequest.objects.filter(teacher=request.user).order_by('-created_at')
    
    # Substitutions for today (used in rendering timetable logic overriden names)
    subs_today = SubstituteTimetable.objects.filter(date=date.today())
    
    # Parse multiple subjects
    teacher_subjects = [s.strip() for s in request.user.teacher_subject.split(",")] if request.user.teacher_subject else []
    
    # Calculate what classes this teacher actually teaches based on the master semester curriculum
    from .timetable_generator import ODD_SEMESTER_SUBJECTS, EVEN_SEMESTER_SUBJECTS
    teacher_classes = set()
    for sub in teacher_subjects:
        for cls, cls_subjects in ODD_SEMESTER_SUBJECTS.items():
            for s_info in cls_subjects:
                if sub == s_info[0]:
                    teacher_classes.add(cls)
        for cls, cls_subjects in EVEN_SEMESTER_SUBJECTS.items():
            for s_info in cls_subjects:
                if sub == s_info[0]:
                    teacher_classes.add(cls)
    teacher_classes = sorted(list(teacher_classes))

    return render(request, "accounts/teacher_dashboard.html", {
        "user": request.user,
        "teacher_subjects": teacher_subjects,
        "teacher_classes": teacher_classes,
        "notifications": notifications,
        "timetable": timetable,
        "subs_today": subs_today,
        "attendance_docs": attendance_docs,
        "assignments": assignments,
        "submissions": submissions,
        "leave_requests": leave_requests
    })


@login_required(login_url="login")
def hod_dashboard(request):
    timetable = ClassTimetable.objects.all()
    notifications = Notification.objects.filter(sender=request.user).order_by('-created_at')
    attendance_docs = AttendanceDoc.objects.all().order_by('-uploaded_at')
    
    # Create maps for javascript subject filtering
    class_subjects_map = {}
    for cls, subjs in ODD_SEMESTER_SUBJECTS.items():
        class_subjects_map[cls] = [s[0] for s in subjs]
    teachers = CustomUser.objects.filter(role="teacher")
    students = CustomUser.objects.filter(role="student").order_by('student_class')
    
    from .models import LeaveRequest, SubstituteTimetable, HODAttendanceDoc
    leave_requests = LeaveRequest.objects.all().order_by('-created_at')
    substitutions = SubstituteTimetable.objects.all().order_by('-date', 'original_timetable__class_name', 'period_number')
    hod_attendance_docs = HODAttendanceDoc.objects.filter(hod=request.user).order_by('-uploaded_at')

    return render(request, 'accounts/hod_dashboard.html', {
        "timetable": timetable,
        "notifications": notifications,
        "attendance_docs": attendance_docs,
        "class_subjects_map_json": json.dumps(class_subjects_map),
        "teachers": teachers,
        "students": students,
        "leave_requests": leave_requests,
        "substitutions": substitutions,
        "hod_attendance_docs": hod_attendance_docs
    })


@login_required(login_url="login")
def send_hod_notification(request):
    if request.method == "POST":
        message = request.POST.get("message")
        target_type = request.POST.get("target_type") # 'teacher' or 'student'
        
        if target_type == "teacher":
            teacher_id = request.POST.get("teacher_id")
            if teacher_id == "all":
                teachers = CustomUser.objects.filter(role="teacher")
                for teacher in teachers:
                    Notification.objects.create(sender=request.user, receiver=teacher, message=message)
            else:
                teacher = CustomUser.objects.get(id=teacher_id)
                Notification.objects.create(sender=request.user, receiver=teacher, message=message)
            messages.success(request, "Notification sent to teacher(s) successfully!")
            
        elif target_type == "student":
            student_id = request.POST.get("student_id")
            if student_id == "all":
                students = CustomUser.objects.filter(role="student")
                for student in students:
                    Notification.objects.create(sender=request.user, receiver=student, message=message)
            else:
                student = CustomUser.objects.get(id=student_id)
                Notification.objects.create(sender=request.user, receiver=student, message=message)
            messages.success(request, "Notification sent to student(s) successfully!")

        return redirect("hod_dashboard")

    return redirect("hod_dashboard")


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

@login_required
def generate_odd_timetable(request):
    if request.user.role != 'hod':
        return JsonResponse({'status': 'error', 'message': 'Unauthorized'}, status=403)
        
    try:
        # Clear existing odd semester timetables
        ClassTimetable.objects.filter(class_name__in=['CPS1', 'CPS3', 'CPS5']).delete()
        
        generator = TimetableGenerator('odd')
        schedule = generator.generate()
        
        # Save to database
        for cls, days_data in schedule.items():
            for day, periods in days_data.items():
                obj = ClassTimetable.objects.create(
                    class_name=cls,
                    day=day,
                    period1=periods[1]["name"] if periods[1] and isinstance(periods[1], dict) else (periods[1] or ""),
                    period2=periods[2]["name"] if periods[2] and isinstance(periods[2], dict) else (periods[2] or ""),
                    period3=periods[3]["name"] if periods[3] and isinstance(periods[3], dict) else (periods[3] or ""),
                    period4=periods[4]["name"] if periods[4] and isinstance(periods[4], dict) else (periods[4] or ""),
                    period5=periods[5]["name"] if periods[5] and isinstance(periods[5], dict) else (periods[5] or ""),
                    period6=periods[6]["name"] if periods[6] and isinstance(periods[6], dict) else (periods[6] or "")
                )
        return JsonResponse({'status': 'success', 'message': 'Odd semesters generated successfully'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

@login_required
def generate_even_timetable(request):
    if request.user.role != 'hod':
        return JsonResponse({'status': 'error', 'message': 'Unauthorized'}, status=403)
        
    try:
        # Clear existing even semester timetables
        ClassTimetable.objects.filter(class_name__in=['CPS2', 'CPS4', 'CPS6']).delete()
        
        generator = TimetableGenerator('even')
        schedule = generator.generate()
        
        # Save to database
        for cls, days_data in schedule.items():
            for day, periods in days_data.items():
                obj = ClassTimetable.objects.create(
                    class_name=cls,
                    day=day,
                    period1=periods[1]["name"] if periods[1] and isinstance(periods[1], dict) else (periods[1] or ""),
                    period2=periods[2]["name"] if periods[2] and isinstance(periods[2], dict) else (periods[2] or ""),
                    period3=periods[3]["name"] if periods[3] and isinstance(periods[3], dict) else (periods[3] or ""),
                    period4=periods[4]["name"] if periods[4] and isinstance(periods[4], dict) else (periods[4] or ""),
                    period5=periods[5]["name"] if periods[5] and isinstance(periods[5], dict) else (periods[5] or ""),
                    period6=periods[6]["name"] if periods[6] and isinstance(periods[6], dict) else (periods[6] or "")
                )
        return JsonResponse({'status': 'success', 'message': 'Even semesters generated successfully'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

@login_required
def clear_odd_timetable(request):
    if request.user.role != 'hod':
        return JsonResponse({'status': 'error', 'message': 'Unauthorized'}, status=403)
        
    try:
        ClassTimetable.objects.filter(class_name__in=['CPS1', 'CPS3', 'CPS5']).delete()
        return JsonResponse({'status': 'success', 'message': 'Odd semesters cleared successfully'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

@login_required
def clear_even_timetable(request):
    if request.user.role != 'hod':
        return JsonResponse({'status': 'error', 'message': 'Unauthorized'}, status=403)
        
    try:
        ClassTimetable.objects.filter(class_name__in=['CPS2', 'CPS4', 'CPS6']).delete()
        return JsonResponse({'status': 'success', 'message': 'Even semesters cleared successfully'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

@login_required(login_url="login")
def upload_hod_attendance(request):
    if request.method == "POST":
        student_class = request.POST.get("student_class")
        doc_type = request.POST.get("doc_type")
        title = request.POST.get("title")
        document = request.FILES.get("document")

        if student_class and doc_type and title and document:
            from .models import HODAttendanceDoc
            HODAttendanceDoc.objects.create(
                hod=request.user,
                student_class=student_class,
                doc_type=doc_type,
                title=title,
                document=document
            )
            messages.success(request, f"Consolidated Attendance ({title}) uploaded successfully for {student_class}.")
        else:
            messages.error(request, "Failed to upload. Missing required fields.")
            
    return redirect("hod_dashboard")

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

@login_required(login_url="login")
def request_leave(request):
    from .models import LeaveRequest
    if request.method == "POST":
        leave_date = request.POST.get("leave_date")
        message = request.POST.get("message")
        
        if leave_date:
            LeaveRequest.objects.create(
                teacher=request.user,
                leave_date=leave_date,
                message=message
            )
            messages.success(request, "Leave request submitted to HOD successfully.")
        else:
            messages.error(request, "Leave date is required.")
            
    return redirect("teacher_dashboard")

@login_required(login_url="login")
def auto_schedule_substitute(request):
    from .models import LeaveRequest, SubstituteTimetable
    from datetime import datetime
    
    if request.user.role != "hod":
        messages.error(request, "Unauthorized")
        return redirect("login")
        
    if request.method == "POST":
        request_id = request.POST.get("request_id")
        try:
            leave_req = LeaveRequest.objects.get(id=request_id)
            if leave_req.status != "Pending":
                messages.error(request, "Leave request already processed.")
                return redirect("hod_dashboard")
                
            leave_date = leave_req.leave_date
            
            # Figure out which day of the week this is to query the Timetable
            # 0=Monday, 1=Tuesday, etc.
            day_index = leave_date.weekday()
            days_map = {0: "Monday", 1: "Tuesday", 2: "Wednesday", 3: "Thursday", 4: "Friday"}
            
            # Saturdays/Sundays aren't standard in our generator array
            if day_index > 4:
                leave_req.status = "Approved" # Nothing to schedule
                leave_req.save()
                messages.success(request, "Leave approved (Weekend). No scheduling needed.")
                return redirect("hod_dashboard")
                
            day_str = days_map[day_index]
            # The teacher's actual database username might not match the hardcoded name in the python generator ('ali', 'raseena', etc.)
            # But the subjects they selected will definitely match!
            teacher_subjects = [s.strip() for s in leave_req.teacher.teacher_subject.split(",")] if leave_req.teacher.teacher_subject else []
            
            timetables = ClassTimetable.objects.filter(day=day_str)
            periods_to_sub = []
            
            for t in timetables:
                for p in range(1, 7):
                    val = getattr(t, f"period{p}")
                    if val:
                        # If any subject this teacher signed up for is in the timetable slot, they teach this slot!
                        for sub in teacher_subjects:
                            if sub in val:
                                periods_to_sub.append((t, p))
                                break
                
            if not periods_to_sub:
                leave_req.status = "Approved"
                leave_req.save()
                messages.warning(request, f"Leave approved, but no substitution needed: We looked at {day_str} and couldn't find any classes matching your subjects: {teacher_subjects}")
                return redirect("hod_dashboard")
                
            all_teachers = list(CustomUser.objects.filter(role="teacher").exclude(id=leave_req.teacher.id))
            
            subs_assigned = 0
            
            for t_obj, p_num in periods_to_sub:
                # Build a master list of all subjects taught to this specific class across the week
                class_all_days = ClassTimetable.objects.filter(class_name=t_obj.class_name)
                class_subjects_masterlist = set()
                for c_t in class_all_days:
                    for p in range(1, 7):
                        val = getattr(c_t, f"period{p}")
                        if val:
                            # e.g "Math II (harifa)" -> strip out the (harifa)
                            subj_clean = val.split("(")[0].strip()
                            class_subjects_masterlist.add(subj_clean)

                available_teachers = []
                for possible_sub in all_teachers:
                    sub_subjects = [s.strip() for s in possible_sub.teacher_subject.split(",")] if possible_sub.teacher_subject else []
                    
                    # Constraint: The substitute MUST be a teacher who already teaches this class
                    teaches_this_class = False
                    for s_s in sub_subjects:
                        if s_s in class_subjects_masterlist:
                            teaches_this_class = True
                            break
                            
                    if not teaches_this_class:
                        continue
                        
                    # Check core timetable to ensure they aren't busy
                    is_busy_core = False
                    for check_t in timetables:
                        p_attr = getattr(check_t, f"period{p_num}")
                        if p_attr:
                            for sub_s in sub_subjects:
                                if sub_s and sub_s in p_attr:
                                    is_busy_core = True
                                    break
                        if is_busy_core:
                            break
                    
                    if is_busy_core:
                        continue
                        
                    # Check substitute timetable to ensure they haven't already been assigned a sub for this date+period
                    is_subbing = SubstituteTimetable.objects.filter(
                        date=leave_date, 
                        period_number=p_num, 
                        substitute_teacher=possible_sub
                    ).exists()
                    
                    if not is_subbing:
                        available_teachers.append(possible_sub)
                        
                if available_teachers:
                    # Pick one randomly or simply the first one
                    import random
                    chosen_sub = random.choice(available_teachers)
                    
                    SubstituteTimetable.objects.create(
                        original_timetable=t_obj,
                        date=leave_date,
                        absent_teacher=leave_req.teacher,
                        substitute_teacher=chosen_sub,
                        period_number=p_num
                    )
                    
                    # Notify the substitute
                    import_db_Notification = Notification
                    import_db_Notification.objects.create(
                        sender=request.user,
                        receiver=chosen_sub,
                        message=f"You have been auto-assigned to substitute for {leave_req.teacher.first_name} in {t_obj.class_name} on {leave_date.strftime('%b %d, %Y')} during Period {p_num}."
                    )
                    
                    # Notify the students of the class
                    students_in_class = CustomUser.objects.filter(role="student", student_class=t_obj.class_name)
                    for student in students_in_class:
                        import_db_Notification.objects.create(
                            sender=request.user,
                            receiver=student,
                            message=f"Timetable Update: For {leave_date.strftime('%b %d, %Y')} Period {p_num}, {chosen_sub.first_name} will be substituting for {leave_req.teacher.first_name}."
                        )
                        
                    subs_assigned += 1
                    
            if subs_assigned == len(periods_to_sub):
                leave_req.status = "Auto-Scheduled"
                msg = f"Successfully substituted all {subs_assigned} periods for {day_str}!"
            else:
                leave_req.status = "Approved" # Partially scheduled
                msg = f"Diagnostic: Found {len(periods_to_sub)} periods to cover on {day_str}, but only found {subs_assigned} free teachers. Some periods remain unmanned!"
                
            leave_req.save()
            messages.success(request, msg)
            
        except Exception as e:
            messages.error(request, f"System Error during auto-schedule: {str(e)}")
            
    return redirect("hod_dashboard")
