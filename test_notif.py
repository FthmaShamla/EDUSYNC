import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "myschool.settings")
django.setup()

from accounts.models import CustomUser, Notification

def test_notification():
    try:
        sender = CustomUser.objects.filter(role="hod").first()
        receiver = CustomUser.objects.filter(role="teacher").first()
        if not sender or not receiver:
            print("Missing HOD or Teacher")
            return
            
        print(f"Sender: {sender.username}, Receiver: {receiver.username}")
        Notification.objects.create(sender=sender, receiver=receiver, message="Test message")
        print("Success!")
    except Exception as e:
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_notification()
