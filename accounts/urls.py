from django.urls import path
from . import views

urlpatterns = [
    path('', views.welcome_page, name='welcome'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('signup/role/', views.signup_role, name='signup_role'),
    path('signup/student/', views.signup_student, name='signup_student'),
    path('signup/teacher/', views.signup_teacher, name='signup_teacher'),
    path('signup/hod/', views.signup_hod, name='signup_hod'),
    path('dashboard/student/', views.student_dashboard, name='student_dashboard'),
    path('dashboard/teacher/', views.teacher_dashboard, name='teacher_dashboard'),
    path('dashboard/hod/', views.hod_dashboard, name='hod_dashboard'),
    path('hod_dashboard/', views.hod_dashboard, name='hod_dashboard'),
    path('send_hod_notification/', views.send_hod_notification, name='send_hod_notification'),
    path('hod_timetable_save/', views.hod_timetable_save, name='hod_timetable_save'),
    path('student_dashboard/', views.student_dashboard, name='student_dashboard'),
    path('upload_attendance_doc/', views.upload_attendance_doc, name='upload_attendance_doc'),
    path('upload_hod_attendance/', views.upload_hod_attendance, name='upload_hod_attendance'),
    path('upload_assignment/', views.upload_assignment, name='upload_assignment'),
    path('submit_assignment/', views.submit_assignment, name='submit_assignment'),
    path('request_leave/', views.request_leave, name='request_leave'),
    path('auto_schedule_substitute/', views.auto_schedule_substitute, name='auto_schedule_substitute'),
    path('generate_odd_timetable/', views.generate_odd_timetable, name='generate_odd_timetable'),
    path('generate_even_timetable/', views.generate_even_timetable, name='generate_even_timetable'),
    path('clear_odd_timetable/', views.clear_odd_timetable, name='clear_odd_timetable'),
    path('clear_even_timetable/', views.clear_even_timetable, name='clear_even_timetable'),
]
