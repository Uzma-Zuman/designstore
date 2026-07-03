from django.urls import path
from . import views

app_name = 'ai_generator'

urlpatterns = [
    path('', views.ai_generator_home, name='home'),
    path('studio/', views.ai_studio, name='studio'),
    path('my-designs/', views.my_designs, name='my_designs'),
    path('design/<int:design_id>/', views.design_detail, name='design_detail'),
    path('prompts/', views.prompt_library, name='prompt_library'),
    path('shared/<uuid:share_uuid>/', views.shared_design, name='shared_design'),

    # API-like endpoints
    path('api/generate/', views.generate_design, name='generate'),
    path('api/design/<int:design_id>/save/', views.save_design, name='save_design'),
    path('api/design/<int:design_id>/favorite/', views.favorite_design, name='favorite_design'),
    path('api/design/<int:design_id>/delete/', views.delete_design, name='delete_design'),
    path('api/design/<int:design_id>/regenerate/', views.regenerate_design, name='regenerate_design'),
    path('api/design/<int:design_id>/edit-prompt/', views.edit_prompt, name='edit_prompt'),
    path('api/design/<int:design_id>/share/', views.share_design, name='share_design'),
    path('api/design/<int:design_id>/download/', views.record_download, name='record_download'),

    # Bulk actions
    path('api/bulk/', views.bulk_action, name='bulk_action'),

    # Collections and folders
    path('api/collections/create/', views.create_collection, name='create_collection'),
    path('api/collections/<int:collection_id>/delete/', views.delete_collection, name='delete_collection'),
    path('api/folders/create/', views.create_folder, name='create_folder'),
    path('api/folders/<int:folder_id>/delete/', views.delete_folder, name='delete_folder'),

    # Stats
    path('api/stats/', views.user_stats, name='user_stats'),
]
