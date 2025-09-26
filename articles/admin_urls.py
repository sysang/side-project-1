from django.urls import path

from .views import tasks

app_name = 'articles'
urlpatterns = [
    path('execute/<int:generator_id>/', tasks.execute_generating_content, name='execute_generating_content'),
]
