from rest_framework import viewsets
from rest_framework.permissions import IsAdminUser
from .models import Question
from .serializers import QuestionSerializer


class QuestionViewSet(viewsets.ModelViewSet):
    """
    CRUD for Questions (Admin Only)
    """
    serializer_class = QuestionSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        queryset = Question.objects.all().prefetch_related('choices')
        submodule_id = self.request.query_params.get('submodule_id')
        if submodule_id:
            queryset = queryset.filter(sub_module_id=submodule_id)
        return queryset
