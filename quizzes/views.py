from rest_framework import viewsets, status, mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from django.db.models import Sum, Avg, Count
from django.shortcuts import get_object_or_404
from django.utils import timezone

from .models import UserQuizAttempt, UserQuestionResponse
from .serializers import (
    StartQuizSerializer, PublicQuestionSerializer, 
    SubmitQuizSerializer, QuizResultSerializer
)
from questions.models import Question, Choice

class QuizViewSet(viewsets.GenericViewSet):
    permission_classes = [IsAuthenticated]
    queryset = UserQuizAttempt.objects.all()
    serializer_class = QuizResultSerializer

    @action(detail=False, methods=['post'])
    def start(self, request):
        serializer = StartQuizSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        submodule_id = serializer.validated_data['submodule_id']
        count = serializer.validated_data['question_count']
        
        # Select random questions
        questions = list(Question.objects.filter(
            sub_module_id=submodule_id, 
            is_active=True
        ).order_by('?')[:count])
        
        if not questions:
            return Response({"detail": "No questions available for this module"}, status=status.HTTP_404_NOT_FOUND)
        
        with transaction.atomic():
            # Get or Create a practice Quiz container for this submodule
            # This ensures we can track stats by submodule
            from .models import Quiz, QuizType, UserProgress
            
            submodule = questions[0].sub_module # Get from question to be safe or from ID
            
            quiz, _ = Quiz.objects.get_or_create(
                sub_module_id=submodule_id,
                quiz_type=QuizType.SUB_MODULE_PRACTICE,
                defaults={
                    'title': f'Practice: {submodule.name}',
                    'grade': submodule.module.grade,
                    'module': submodule.module,
                }
            )

            attempt = UserQuizAttempt.objects.create(
                user=request.user,
                quiz=quiz,
                is_completed=False,
            )
            
            responses = []
            for q in questions:
                responses.append(UserQuestionResponse(
                    attempt=attempt,
                    question=q,
                    is_correct=False
                ))
            
            UserQuestionResponse.objects.bulk_create(responses)
            
            response_data = {
                "quiz_id": attempt.id,
                "questions": PublicQuestionSerializer(questions, many=True).data
            }
            
            return Response(response_data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def submit(self, request, pk=None):
        attempt = get_object_or_404(UserQuizAttempt, pk=pk, user=request.user)
        
        if attempt.is_completed:
            return Response({"detail": "This quiz has already been submitted"}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = SubmitQuizSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        answers_data = serializer.validated_data['answers']
        
        total_score = 0
        current_correct_count = 0
        current_total_count = 0
        
        with transaction.atomic():
            from .models import UserProgress
            
            existing_responses = {
                res.question_id: res 
                for res in UserQuestionResponse.objects.filter(attempt=attempt)
            }
            
            for answer in answers_data:
                q_id = answer['question_id']
                choice_ids = answer['selected_choice_ids']
                
                if q_id not in existing_responses:
                    continue
                    
                response_obj = existing_responses[q_id]
                question = response_obj.question
                
                valid_choices = list(Choice.objects.filter(id__in=choice_ids, question_id=q_id))
                response_obj.selected_choices.set(valid_choices)
                
                db_correct_choices = set(question.choices.filter(is_correct=True).values_list('id', flat=True))
                user_choice_ids = set(c.id for c in valid_choices)
                
                is_correct = (db_correct_choices == user_choice_ids) and (len(db_correct_choices) > 0)
                
                response_obj.is_correct = is_correct
                response_obj.save()
                
                current_total_count += 1
                if is_correct:
                    total_score += question.points
                    current_correct_count += 1
            
            attempt.score = total_score
            attempt.is_completed = True
            attempt.completed_at = timezone.now()
            attempt.save()
            
            # Update UserProgress
            if attempt.quiz and attempt.quiz.sub_module:
                progress, _ = UserProgress.objects.get_or_create(
                    user=request.user,
                    sub_module=attempt.quiz.sub_module
                )
                progress.questions_attempted += len(existing_responses) # Count all questions offered
                progress.questions_correct += current_correct_count
                
                if progress.questions_attempted > 0:
                    progress.accuracy = round((progress.questions_correct / progress.questions_attempted) * 100, 2)
                    
                progress.last_attempted = timezone.now()
                progress.save()
            
            return Response(QuizResultSerializer(attempt).data)


class ProgressViewSet(viewsets.GenericViewSet):
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        user = request.user
        attempts = UserQuizAttempt.objects.filter(user=user, is_completed=True)
        
        total_quizzes = attempts.count()
        if total_quizzes == 0:
            return Response({
                "total_quizzes": 0,
                "average_score": 0,
                "accuracy_rate": 0,
                "breakdown": {
                    "by_grade": [],
                    "by_module": []
                }
            })
            
        total_correct = UserQuestionResponse.objects.filter(
            attempt__user=user, 
            attempt__is_completed=True, 
            is_correct=True
        ).count()
        total_questions = UserQuestionResponse.objects.filter(
            attempt__user=user, 
            attempt__is_completed=True
        ).count()
        
        accuracy = round((total_correct / total_questions * 100), 2) if total_questions > 0 else 0
        avg_score = attempts.aggregate(Avg('score'))['score__avg'] or 0
        
        # Breakdown by Grade
        from courses.models import Grade, Module
        grade_stats = attempts.values('quiz__grade__name').annotate(
            count=Count('id'),
            avg_score=Avg('score')
        ).order_by('-count')

        # Breakdown by Module
        module_stats = attempts.values('quiz__module__name').annotate(
            count=Count('id'),
            avg_score=Avg('score')
        ).order_by('-count')
        
        return Response({
            "total_quizzes": total_quizzes,
            "average_score": round(avg_score, 2),
            "accuracy_rate": accuracy,
            "breakdown": {
                "by_grade": grade_stats,
                "by_module": module_stats
            }
        })

    @action(detail=False, methods=['get'])
    def history(self, request):
        attempts = UserQuizAttempt.objects.filter(
            user=request.user, 
            is_completed=True
        ).order_by('-completed_at')
        
        page = self.paginate_queryset(attempts)
        if page is not None:
            serializer = QuizResultSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
            
        serializer = QuizResultSerializer(attempts, many=True)
        return Response(serializer.data)
