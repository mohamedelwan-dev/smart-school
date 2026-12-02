import random
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.translation import gettext_lazy as _
from users.models import User
from courses.models import Grade, Module, SubModule
from questions.models import Question, Choice, QuestionType

class Command(BaseCommand):
    help = 'Populates the database with sample data for Grade Gain.'

    def handle(self, *args, **kwargs):
        self.stdout.write('Starting database seeding...')
        
        try:
            with transaction.atomic():
                self.create_users()
                self.create_hierarchy_and_questions()
                
            self.stdout.write(self.style.SUCCESS('Successfully seeded database!'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Seeding failed: {str(e)}'))

    def create_users(self):
        self.stdout.write('Creating users...')
        
        # Admin User
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                password='password123',
                name='GradeGain Admin'
            )
            self.stdout.write('Admin user created (admin/password123)')
        else:
            self.stdout.write('Admin user already exists')

        # Student User
        if not User.objects.filter(username='student').exists():
            User.objects.create_user(
                username='student',
                password='password123',
                name='Sample Student'
            )
            self.stdout.write('Student user created (student/password123)')
        else:
            self.stdout.write('Student user already exists')

    def create_hierarchy_and_questions(self):
        grades_data = [
            'الصف الأول الثانوي',
            'الصف الثاني الثانوي',
            'الصف الثالث الثانوي'
        ]

        for i, grade_name in enumerate(grades_data, 1):
            grade, created = Grade.objects.get_or_create(name=grade_name)
            if created:
                self.stdout.write(f'Created Grade: {grade_name}')
            
            # Create 3 Modules per Grade
            for m_idx in range(1, 4):
                module_name = f'الوحدة {m_idx} - {grade_name}'
                module, m_created = Module.objects.get_or_create(
                    grade=grade,
                    name=module_name,
                    defaults={'description': f'وصف تجريبي للوحدة {m_idx}'}
                )
                if m_created:
                    self.stdout.write(f'  Created Module: {module_name}')

                # Create 4 SubModules per Module
                for s_idx in range(1, 5):
                    submodule_name = f'الدرس {s_idx} - {module_name}'
                    submodule, s_created = SubModule.objects.get_or_create(
                        module=module,
                        name=submodule_name,
                        defaults={'description': f'وصف تجريبي للدرس {s_idx}'}
                    )
                    
                    if s_created:
                        self.stdout.write(f'    Created SubModule: {submodule_name}')
                        self.create_questions(submodule)

    def create_questions(self, submodule):
        for q_idx in range(1, 11):
            question_title = f'السؤال رقم {q_idx} في {submodule.name}'
            question = Question.objects.create(
                sub_module=submodule,
                title=question_title,
                content=f'ما هي نتيجة العملية الحسابية التجريبية رقم {q_idx}؟',
                question_type=random.choice([QuestionType.PREV_EXAM, QuestionType.TRAINING]),
                difficulty=random.randint(1, 5),
                points=random.randint(1, 10),
                time_limit_seconds=60,
                is_active=True
            )

            # Create Choices
            choices_count = random.randint(2, 4)
            correct_idx = random.randint(0, choices_count - 1)
            
            for c_idx in range(choices_count):
                is_correct = (c_idx == correct_idx)
                Choice.objects.create(
                    question=question,
                    text=f'الاختيار {c_idx + 1}',
                    is_correct=is_correct,
                    explanation=f'تفسير الإجابة للاختيار {c_idx + 1}"' if is_correct else ""
                )
