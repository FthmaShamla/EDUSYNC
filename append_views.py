import os
file_path = r"c:\Users\hp\OneDrive\Desktop\poly_project\gitfetch-say\EDUSYNC\accounts\views.py"

delete_views_code = """
@login_required(login_url="login")
def delete_notification(request, notif_id):
    from .models import Notification
    try:
        notification = Notification.objects.get(id=notif_id, sender=request.user)
        notification.delete()
        messages.success(request, "Notification deleted.")
    except Notification.DoesNotExist:
        messages.error(request, "Notification not found or unauthorized.")
    
    referer = request.META.get('HTTP_REFERER')
    from django.urls import reverse
    return redirect(referer if referer else f"{reverse('hod_dashboard')}?section=notifications")

@login_required(login_url="login")
def delete_leave_request(request, leave_id):
    from .models import LeaveRequest
    try:
        leave_req = LeaveRequest.objects.get(id=leave_id, teacher=request.user)
        leave_req.delete()
        messages.success(request, "Leave request deleted.")
    except LeaveRequest.DoesNotExist:
        messages.error(request, "Leave request not found or unauthorized.")
        
    referer = request.META.get('HTTP_REFERER')
    from django.urls import reverse
    return redirect(referer if referer else f"{reverse('teacher_dashboard')}?section=leave")

@login_required(login_url="login")
def delete_assignment(request, assignment_id):
    from .models import Assignment
    try:
        assignment = Assignment.objects.get(id=assignment_id, teacher=request.user)
        assignment.delete()
        messages.success(request, "Assignment deleted.")
    except Assignment.DoesNotExist:
        messages.error(request, "Assignment not found or unauthorized.")
        
    referer = request.META.get('HTTP_REFERER')
    from django.urls import reverse
    return redirect(referer if referer else f"{reverse('teacher_dashboard')}?section=assignments")

@login_required(login_url="login")
def delete_attendance_doc(request, doc_id):
    from .models import AttendanceDoc
    try:
        doc = AttendanceDoc.objects.get(id=doc_id, teacher=request.user)
        doc.delete()
        messages.success(request, "Attendance document deleted.")
    except AttendanceDoc.DoesNotExist:
        messages.error(request, "Attendance document not found or unauthorized.")
        
    referer = request.META.get('HTTP_REFERER')
    from django.urls import reverse
    return redirect(referer if referer else f"{reverse('teacher_dashboard')}?section=attendance")
"""

with open(file_path, "a", encoding="utf-8") as f:
    f.write(delete_views_code)
print("Added delete views to accounts/views.py.")
