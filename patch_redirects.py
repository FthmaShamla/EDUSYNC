import os
import re

file_path = r"c:\Users\hp\OneDrive\Desktop\poly_project\gitfetch-say\EDUSYNC\accounts\views.py"

with open(file_path, "r", encoding="utf-8") as f:
    content = f.text if hasattr(f, "text") else f.read()

# Add reverse import if not there
if "from django.urls import reverse" not in content:
    content = content.replace("from django.shortcuts import render, redirect", "from django.shortcuts import render, redirect\nfrom django.urls import reverse")

# Replace redirect("/xyz_dashboard/?section=abc")
# with return redirect(f"{reverse('xyz_dashboard')}?section=abc")
pattern = r'redirect\("/(student_dashboard|teacher_dashboard|hod_dashboard)/\?section=([^"]+)"\)'
replacement = r'redirect(f"{reverse(\'\1\')}?section=\2")'

new_content = re.sub(pattern, replacement, content)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(new_content)

print("Replaced all absolute redirects with dynamic reverse() calls.")
