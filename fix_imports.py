import os

base_dir = r"d:\Cohort 1 - Hackkathon\codebase\backend"
for root, _, files in os.walk(base_dir):
    for f in files:
        if f.endswith(".py"):
            filepath = os.path.join(root, f)
            with open(filepath, "r", encoding="utf-8") as file:
                content = file.read()
            
            new_content = content.replace("from backend.", "from ")
            new_content = new_content.replace("import backend.", "import ")
            
            if new_content != content:
                with open(filepath, "w", encoding="utf-8") as file:
                    file.write(new_content)
                print(f"Fixed imports in {filepath}")
