from rest_framework import serializers
from .models import UserQuizAttempt, UserQuestionResponse, Quiz
from questions.models import Question, Choice, SubModule


class PublicChoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = ['id', 'text', 'image', 'display_order']


class PublicQuestionSerializer(serializers.ModelSerializer):
    choices = PublicChoiceSerializer(many=True, read_only=True)
    
    class Meta:
        model = Question
        fields = ['id', 'title', 'content', 'image', 'question_type', 'points', 'choices']


class StartQuizSerializer(serializers.Serializer):
    submodule_id = serializers.IntegerField()
    question_count = serializers.IntegerField(default=10, min_value=1, max_value=50)

    def validate_submodule_id(self, value):
        if not SubModule.objects.filter(id=value).exists():
            raise serializers.ValidationError("SubModule does not exist")
        return value


class AnswerSerializer(serializers.Serializer):
    question_id = serializers.IntegerField()
    selected_choice_ids = serializers.ListField(child=serializers.IntegerField(), allow_empty=False)


class SubmitQuizSerializer(serializers.Serializer):
    answers = AnswerSerializer(many=True)


class QuizResultSerializer(serializers.ModelSerializer):
    score = serializers.FloatField()
    percentage = serializers.SerializerMethodField()
    correct_count = serializers.SerializerMethodField()
    wrong_count = serializers.SerializerMethodField()
    questions = serializers.SerializerMethodField()

    class Meta:
        model = UserQuizAttempt
        fields = ['id', 'score', 'percentage', 'correct_count', 'wrong_count', 'questions', 'started_at', 'completed_at']

    def get_percentage(self, obj):
        total_points = sum([r.question.points for r in obj.question_responses.all()])
        if total_points == 0:
            return 0
        return round((obj.score / total_points) * 100, 2)

    def get_correct_count(self, obj):
        return obj.question_responses.filter(is_correct=True).count()

    def get_wrong_count(self, obj):
        return obj.question_responses.filter(is_correct=False).count()

    def get_questions(self, obj):
        # Return detailed breakdown with correct answers revealed
        data = []
        for response in obj.question_responses.select_related('question').all():
            q_data = PublicQuestionSerializer(response.question).data
            # Add correct choices
            correct_choices = response.question.choices.filter(is_correct=True)
            q_data['correct_choice_ids'] = [c.id for c in correct_choices]
            q_data['user_choice_ids'] = [c.id for c in response.selected_choices.all()]
            q_data['is_correct'] = response.is_correct
            q_data['explanation'] = correct_choices.first().explanation if correct_choices.exists() else ""
            data.append(q_data)
        return data
