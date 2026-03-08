import os
import django
import requests

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "myschool.settings")
django.setup()

from accounts.models import CustomUser

def live_test():
    # Setup HOD user password
    hod = CustomUser.objects.filter(role="hod").first()
    if not hod:
        print("No HOD found.")
        return
        
    hod.set_password('testpassword123')
    hod.save()
    username = hod.username
    print(f"Testing with HOD: {username}")
    
    session = requests.Session()
    
    # 1. Get login page to grab CSRF
    response = session.get('http://127.0.0.1:8000/login/')
    csrf_token = session.cookies.get('csrftoken', '')
    
    # 2. Login
    login_data = {
        'username': username,
        'password': 'testpassword123',
        'csrfmiddlewaretoken': csrf_token
    }
    
    res_login = session.post('http://127.0.0.1:8000/login/', data=login_data, headers={'Referer': 'http://127.0.0.1:8000/login/'})
    
    # 3. Get HOD dashboard csrf
    res_dash = session.get('http://127.0.0.1:8000/hod_dashboard/')
    csrf_token = session.cookies.get('csrftoken', csrf_token)
    
    # 4. Post send_hod_notification
    post_data = {
        'target_type': 'teacher',
        'teacher_id': 'all',
        'message': 'Test from live script',
        'csrfmiddlewaretoken': csrf_token
    }
    
    res_post = session.post('http://127.0.0.1:8000/send_hod_notification/', data=post_data, headers={'Referer': 'http://127.0.0.1:8000/hod_dashboard/'})
    
    print("Final Status Code:", res_post.status_code)
    print("Current URL:", res_post.url)
    
    if res_post.status_code >= 400:
        print("ERROR RESPONSE:")
        print(res_post.text[:1000])

if __name__ == "__main__":
    live_test()
