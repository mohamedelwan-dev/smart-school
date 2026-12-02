from django.conf import settings
from django.contrib import admin
from django.urls import path, include
from django.conf.urls.static import static

from gradegain.views import health_check  

urlpatterns = [
    path('backend/', include([
        path('admin/', admin.site.urls),
        path('api/', include([
            path('auth/', include('authentication.urls')),
            path('users/', include('users.urls')),
            path('courses/', include('courses.urls')),
            path('questions/', include('questions.urls')),
            path('quizzes/', include('quizzes.urls')),
            path('progress/', include('quizzes.progress_urls')),
            path('health/', health_check, name='health_check'),  
        ])),
    ])),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)