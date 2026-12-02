from rest_framework import serializers
from .models import Grade, Module, SubModule


class SubModuleSerializer(serializers.ModelSerializer):
    questions_count = serializers.IntegerField(source='questions.count', read_only=True)

    class Meta:
        model = SubModule
        fields = ['id', 'name', 'description', 'is_active', 'questions_count']


class ModuleSerializer(serializers.ModelSerializer):
    submodules = SubModuleSerializer(many=True, read_only=True)
    submodules_count = serializers.IntegerField(source='submodules.count', read_only=True)

    class Meta:
        model = Module
        fields = ['id', 'name', 'description', 'is_active', 'submodules', 'submodules_count']


class GradeSerializer(serializers.ModelSerializer):
    modules_count = serializers.IntegerField(source='modules.count', read_only=True)

    class Meta:
        model = Grade
        fields = ['id', 'name', 'modules_count']
