from django.urls import path
from . import views

app_name = 'designs'

urlpatterns = [
    path('', views.design_list, name='design_list'),
    path('category/<slug:slug>/', views.category_detail, name='category_detail'),
    path('category/<slug:cat_slug>/<slug:sub_slug>/', views.subcategory_detail, name='subcategory_detail'),
    path('<int:id>/', views.design_detail, name='design_detail'),
    path('<int:id>/wishlist/', views.wishlist_toggle, name='wishlist_toggle'),
    path('<int:id>/download/', views.download_design, name='download_design'),
    path('<int:id>/download/package/', views.download_package, name='download_package'),
    path('<int:id>/download/<str:file_type>/', views.download_file_type, name='download_file_type'),
    path('<int:id>/review/', views.add_review, name='add_review'),
    path('downloads/', views.download_history_view, name='download_history'),
    path('download/token/<str:token>/', views.download_token, name='download_token'),
    path('search/', views.search, name='search'),
    path('search/live/', views.live_search, name='live_search'),
]
