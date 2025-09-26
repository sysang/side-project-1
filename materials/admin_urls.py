from django.urls import path

from .views import materials, multiple, tasks


app_name = 'materials'
urlpatterns = [
    path('', materials.index, name='index'),
    path('edit/<int:document_id>/', materials.edit, name='edit'),
    path('delete/<int:document_id>/', materials.delete, name='delete'),
    path('import/<int:document_id>/', tasks.import_text, name='import_text'),

    path('multiple/add/', multiple.add, name='add_multiple'),
    path('multiple/<int:doc_id>/', multiple.edit, name='edit_multiple'),
    path('multiple/<int:doc_id>/delete/', multiple.delete, name='delete_multiple'),
]
