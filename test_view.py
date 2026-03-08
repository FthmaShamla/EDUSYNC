import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "myschool.settings")
django.setup()

from django.test import Client
from accounts.models import CustomUser

def test_view():
    client = Client(enforce_csrf_checks=False)
    hod = CustomUser.objects.filter(role="hod").first()
    if not hod:
        print("No HOD found!")
        return
        
    client.force_login(hod)
    
    # Try sending to all teachers
    response = client.post('/send_hod_notification/', {
        'target_type': 'teacher',
        'teacher_id': 'all',
        'message': 'Test from script'
    })
    
    print("Response status code:", response.status_code)
    if response.status_code >= 400:
        with open("error_output.html", "wb") as f:
            f.write(response.content)
        print("Error content written to error_output.html")
        
    # Try sending to specific teacher
    teacher = CustomUser.objects.filter(role="teacher").first()
    if teacher:
        response2 = client.post('/send_hod_notification/', {
            'target_type': 'teacher',
            'teacher_id': str(teacher.id),
            'message': 'Test from script 2'
        })
        print("Response 2 status code:", response2.status_code)
        if response2.status_code >= 400:
            with open("error_output.html", "wb") as f:
                f.write(response2.content)
            print("Error content 2 written to error_output.html")

if __name__ == "__main__":
    test_view()
