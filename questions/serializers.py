from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from .models import Question, Choice, QuestionType


class ChoiceSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(required=False)

    class Meta:
        model = Choice
        fields = ['id', 'text', 'is_correct', 'explanation', 'display_order']


class QuestionSerializer(serializers.ModelSerializer):
    choices = ChoiceSerializer(many=True)
    type_display = serializers.CharField(source='get_question_type_display', read_only=True)

    class Meta:
        model = Question
        fields = [
            'id', 'sub_module', 'title', 'content', 'image',
            'question_type', 'type_display', 'difficulty', 'points',
            'time_limit_seconds', 'is_active', 'choices', 'tags'
        ]

    def validate_choices(self, value):
        if len(value) < 2:
            raise serializers.ValidationError(_("يجب إضافة خيارين على الأقل للسؤال"))
        
        correct_answers = [c for c in value if c.get('is_correct')]
        if not correct_answers:
            raise serializers.ValidationError(_("يجب تحديد إجابة صحيحة واحدة على الأقل"))
        
        return value

    def create(self, validated_data):
        choices_data = validated_data.pop('choices')
        question = Question.objects.create(**validated_data)
        
        for choice in choices_data:
            Choice.objects.create(question=question, **choice)
            
        return question

    def update(self, instance, validated_data):
        choices_data = validated_data.pop('choices', None)
        
        # Update question fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        # Update choices if provided
        if choices_data is not None:
            # Simple strategy: Delete all and recreate (easiest for now, though not most efficient for production update with IDs)
            # A better approach if preserving IDs is needed:
            # existing_ids = [c['id'] for c in choices_data if 'id' in c]
            # instance.choices.exclude(id__in=existing_ids).delete()
            # ... update/create logic ...
            
            # Since user says "Production Ready" but simplest for "Frontend to start"
            # I'll implement a robust update that respects existing IDs to avoid breaking user history if referenced (though UserAnswer references Choice)
            
            # 1. Identify IDs to keep
            keep_ids = []
            for c_data in choices_data:
                if 'id' in c_data:
                    keep_ids.append(c_data['id'])
            
            # 2. Delete removed choices
            instance.choices.exclude(id__in=keep_ids).delete()
            
            # 3. Update or Create
            for c_data in choices_data:
                c_id = c_data.get('id')
                if c_id:
                    c_instance = Choice.objects.get(id=c_id, question=instance)
                    for k, v in c_data.items():
                        if k != 'id':
                            setattr(c_instance, k, v)
                    c_instance.save()
                else:
                    Choice.objects.create(question=instance, **c_data)

        return instance
