from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Grade, Module, SubModule
from .serializers import GradeSerializer, ModuleSerializer, SubModuleSerializer


class GradeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Grade.objects.prefetch_related('modules').all()
    serializer_class = GradeSerializer

    @action(detail=True, methods=['get'])
    def modules(self, request, pk=None):
        grade = self.get_object()
        modules = grade.modules.filter(is_active=True).prefetch_related('submodules')
        serializer = ModuleSerializer(modules, many=True)
        return Response(serializer.data)


class ModuleViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Module.objects.prefetch_related('submodules').all()
    serializer_class = ModuleSerializer

    @action(detail=True, methods=['get'])
    def submodules(self, request, pk=None):
        module = self.get_object()
        submodules = module.submodules.filter(is_active=True).prefetch_related('questions')
        serializer = SubModuleSerializer(submodules, many=True)
        return Response(serializer.data)


class SubModuleViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = SubModule.objects.prefetch_related('questions').all()
    serializer_class = SubModuleSerializer
