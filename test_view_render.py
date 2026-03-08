import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "myschool.settings")
django.setup()

from django.test import RequestFactory
from accounts.models import CustomUser
from accounts.views import hod_dashboard

def run_test():
    factory = RequestFactory()
    hod = CustomUser.objects.filter(role="hod").first()
    
    if not hod:
        print("HOD not found.")
        return
        
    request = factory.get('/hod_dashboard/')
    request.user = hod
    
    from django.contrib.sessions.middleware import SessionMiddleware
    from django.contrib.messages.middleware import MessageMiddleware
    
    middleware = SessionMiddleware(lambda r: None)
    middleware.process_request(request)
    request.session.save()
    
    msg_middleware = MessageMiddleware(lambda r: None)
    msg_middleware.process_request(request)
    
    try:
        response = hod_dashboard(request)
        print("Success! Response status:", response.status_code)
    except Exception as e:
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_test()
