import gradebook.grading
from gradebook import parse_line, grade, passing
from gradebook.grading import grade as calculate_grade


records = [parse_line("Alice:92"), parse_line("Bob:55")]
print(" | ".join(f"{name}: {score} ({grade(score)})" for name, score in records))
print("Passing:", passing(records))
print("Aliased grade:", calculate_grade(92))
print("Module grade:", gradebook.grading.grade(92))

# A local json.py beside run.py would shadow the standard-library json module
# because Python searches the script directory early in sys.path. Do not create it.

# REFLECTION: Keep __init__.py light because it runs when the package is imported;
# slow work or side effects would affect every program importing the package.