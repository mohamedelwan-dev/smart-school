from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import GradeViewSet, ModuleViewSet, SubModuleViewSet

router = DefaultRouter()
router.register('grades', GradeViewSet)
router.register('modules', ModuleViewSet)
router.register('submodules', SubModuleViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
