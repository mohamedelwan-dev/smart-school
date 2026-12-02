import json
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from courses.models import Grade, Module, SubModule
from questions.models import Question, Choice
from quizzes.models import UserQuizAttempt

User = get_user_model()

class BackendSmokeTest(TestCase):
    def setUp(self):
        self.client = Client()
        # Create hierarchy
        self.grade = Grade.objects.create(name="Grade 1")
        self.module = Module.objects.create(grade=self.grade, name="Module 1")
        self.submodule = SubModule.objects.create(module=self.module, name="SubModule 1")
        
        # Create questions
        for i in range(5):
            q = Question.objects.create(
                sub_module=self.submodule, 
                title=f"Q{i}", 
                points=10
            )
            Choice.objects.create(question=q, text="C1", is_correct=True)
            Choice.objects.create(question=q, text="C2", is_correct=False)
            
        self.register_data = {
            "username": "testuser",
            "name": "Test User",
            "password": "password123",
            "confirm_password": "password123"
        }

    def test_registration_and_login(self):
        # Registration
        response = self.client.post(
            reverse('register'), 
            data=json.dumps(self.register_data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 201)
        self.assertIn('access', response.data)
        
        # Login
        login_data = {"username": "testuser", "password": "password123"}
        response = self.client.post(
            reverse('login'), 
            data=json.dumps(login_data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.token = response.data['access']

    def test_quiz_workflow(self):
        # Create user
        user = User.objects.create_user(username='player', password='password123')
        self.client.login(username='player', password='password123')
        
        # Start Quiz
        start_url = reverse('quizzes-start')
        response = self.client.post(
            start_url,
            data=json.dumps({"submodule_id": self.submodule.id, "question_count": 5}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 201)
        quiz_id = response.data['quiz_id']
        question_id = response.data['questions'][0]['id']
        choice_id = response.data['questions'][0]['choices'][0]['id']
        
        # Submit Quiz
        submit_url = reverse('quizzes-submit', kwargs={'pk': quiz_id})
        submit_data = {
            "answers": [
                {"question_id": question_id, "selected_choice_ids": [choice_id]}
            ]
        }
        response = self.client.post(
            submit_url,
            data=json.dumps(submit_data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn('score', response.data)
        
        # Prevent double submission
        response = self.client.post(
            submit_url,
            data=json.dumps(submit_data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)

    def test_admin_protection(self):
        User.objects.create_user(username='commoner', password='password123')
        self.client.login(username='commoner', password='password123')
        
        response = self.client.get(reverse('questions-list'))
        self.assertEqual(response.status_code, 403) # Forbidden for non-admin
