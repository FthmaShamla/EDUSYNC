import os
file_path = r"c:\Users\hp\OneDrive\Desktop\poly_project\gitfetch-say\EDUSYNC\accounts\views.py"

with open(file_path, "r", encoding="utf-8") as f:
    lines = f.readlines()

new_lines = []
for line in lines:
    if "redirect(f\"{reverse(\\'" in line:
        line = line.replace("\\'", "'")
    new_lines.append(line)

with open(file_path, "w", encoding="utf-8") as f:
    f.writelines(new_lines)
print("Fixed backslash inside f-strings.")
