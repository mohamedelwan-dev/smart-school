import os
import django
import sys

# Set up Django environment
sys.path.append('e:\\My Projects\\grade-gain\\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gradegain.settings')
django.setup()

from courses.models import Grade, Module, SubModule
from questions.models import Question, Choice
from quizzes.models import UserQuizAttempt, UserQuestionResponse

def report_counts():
    models = [
        Grade, Module, SubModule, Question, Choice, 
        UserQuizAttempt, UserQuestionResponse
    ]
    print("--- Database Record Counts ---")
    for model in models:
        print(f"{model.__name__}: {model.objects.count()}")

if __name__ == "__main__":
    report_counts()
