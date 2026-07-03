from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.admin_dashboard, name='index'),

    # Designs
    path('designs/', views.design_list, name='design_list'),
    path('designs/create/', views.design_create, name='design_create'),
    path('designs/<int:pk>/edit/', views.design_edit, name='design_edit'),
    path('designs/<int:pk>/delete/', views.design_delete, name='design_delete'),
    path('designs/<int:pk>/duplicate/', views.design_duplicate, name='design_duplicate'),
    path('designs/<int:pk>/toggle/<str:flag>/', views.design_toggle_flag, name='design_toggle_flag'),
    path('designs/<int:pk>/archive/', views.design_archive, name='design_archive'),
    path('designs/<int:pk>/restore/', views.design_restore, name='design_restore'),
    path('designs/bulk-action/', views.design_bulk_action, name='design_bulk_action'),

    # Categories
    path('categories/', views.category_list, name='category_list'),
    path('categories/create/', views.category_create, name='category_create'),
    path('categories/<int:pk>/edit/', views.category_edit, name='category_edit'),
    path('categories/<int:pk>/delete/', views.category_delete, name='category_delete'),
    path('categories/<int:pk>/toggle/', views.category_toggle, name='category_toggle'),

    # Sub Categories
    path('subcategories/', views.subcategory_list, name='subcategory_list'),
    path('subcategories/create/', views.subcategory_create, name='subcategory_create'),
    path('subcategories/<int:pk>/edit/', views.subcategory_edit, name='subcategory_edit'),
    path('subcategories/<int:pk>/delete/', views.subcategory_delete, name='subcategory_delete'),

    # Users
    path('users/', views.user_list, name='user_list'),
    path('users/<int:pk>/', views.user_view_detail, name='user_detail'),
    path('users/<int:pk>/edit/', views.user_edit, name='user_edit'),
    path('users/<int:pk>/toggle/', views.user_toggle_active, name='user_toggle_active'),
    path('users/<int:pk>/delete/', views.user_delete, name='user_delete'),
    path('users/<int:pk>/reset-password/', views.user_reset_password, name='user_reset_password'),

    # Orders
    path('orders/', views.order_list, name='order_list'),
    path('orders/<int:pk>/', views.order_detail, name='order_detail'),
    path('orders/<int:pk>/status/', views.order_update_status, name='order_update_status'),
    path('orders/<int:pk>/delete/', views.order_delete, name='order_delete'),

    # Payments
    path('payments/', views.payment_list, name='payment_list'),
    path('transactions/', views.transaction_list, name='transaction_list'),

    # Reviews
    path('reviews/', views.review_list, name='review_list'),
    path('reviews/<int:pk>/approve/', views.review_approve, name='review_approve'),
    path('reviews/<int:pk>/edit/', views.review_edit, name='review_edit'),
    path('reviews/<int:pk>/delete/', views.review_delete, name='review_delete'),
    path('reviews/<int:pk>/pin/', views.review_toggle_pin, name='review_toggle_pin'),
    path('reviews/<int:pk>/feature/', views.review_toggle_feature, name='review_toggle_feature'),

    # Blog
    path('blog/', views.blog_list, name='blog_list'),
    path('blog/create/', views.blog_create, name='blog_create'),
    path('blog/<int:pk>/edit/', views.blog_edit, name='blog_edit'),
    path('blog/<int:pk>/delete/', views.blog_delete, name='blog_delete'),
    path('blog/<int:pk>/toggle/', views.blog_toggle_publish, name='blog_toggle_publish'),

    # Blog Categories
    path('blog-categories/', views.blog_category_list, name='blog_category_list'),
    path('blog-categories/create/', views.blog_category_create, name='blog_category_create'),
    path('blog-categories/<int:pk>/edit/', views.blog_category_edit, name='blog_category_edit'),
    path('blog-categories/<int:pk>/delete/', views.blog_category_delete, name='blog_category_delete'),

    # Comments
    path('comments/', views.comment_list, name='comment_list'),
    path('comments/<int:pk>/approve/', views.comment_approve, name='comment_approve'),
    path('comments/<int:pk>/delete/', views.comment_delete, name='comment_delete'),
    path('comments/<int:pk>/reply/', views.comment_reply, name='comment_reply'),

    # Coupons
    path('coupons/', views.coupon_list, name='coupon_list'),
    path('coupons/create/', views.coupon_create, name='coupon_create'),
    path('coupons/<int:pk>/edit/', views.coupon_edit, name='coupon_edit'),
    path('coupons/<int:pk>/delete/', views.coupon_delete, name='coupon_delete'),

    # Contacts
    path('contacts/', views.contact_list, name='contact_list'),
    path('contacts/<int:pk>/mark-read/', views.contact_mark_read, name='contact_mark_read'),
    path('contacts/<int:pk>/delete/', views.contact_delete, name='contact_delete'),

    # Custom Orders
    path('custom-orders/', views.custom_order_list, name='custom_order_list'),
    path('custom-orders/<int:pk>/update/', views.custom_order_update, name='custom_order_update'),
    path('custom-orders/<int:pk>/delete/', views.custom_order_delete, name='custom_order_delete'),

    # Newsletter
    path('newsletter/', views.newsletter_list, name='newsletter_list'),
    path('newsletter/<int:pk>/delete/', views.newsletter_delete, name='newsletter_delete'),
    path('newsletter/export/', views.newsletter_export, name='newsletter_export'),

    # Testimonials
    path('testimonials/', views.testimonial_list, name='testimonial_list'),
    path('testimonials/create/', views.testimonial_create, name='testimonial_create'),
    path('testimonials/<int:pk>/edit/', views.testimonial_edit, name='testimonial_edit'),
    path('testimonials/<int:pk>/delete/', views.testimonial_delete, name='testimonial_delete'),

    # FAQ
    path('faq/', views.faq_list, name='faq_list'),
    path('faq/create/', views.faq_create, name='faq_create'),
    path('faq/<int:pk>/edit/', views.faq_edit, name='faq_edit'),
    path('faq/<int:pk>/delete/', views.faq_delete, name='faq_delete'),

    # Settings
    path('settings/', views.settings_view, name='settings'),

    # SEO
    path('seo/', views.seo_manager, name='seo_manager'),

    # Homepage
    path('homepage/', views.homepage_manager, name='homepage_manager'),

    # Navigation
    path('navigation/', views.navigation_manager, name='navigation_manager'),
    path('navigation/<int:pk>/edit/', views.navigation_edit, name='navigation_edit'),
    path('navigation/<int:pk>/delete/', views.navigation_delete, name='navigation_delete'),

    # Footer
    path('footer/', views.footer_manager, name='footer_manager'),
    path('footer/<int:pk>/edit/', views.footer_edit, name='footer_edit'),
    path('footer/<int:pk>/delete/', views.footer_delete, name='footer_delete'),

    # Pricing Plans
    path('pricing-plans/', views.pricing_plan_list, name='pricing_plan_list'),
    path('pricing-plans/create/', views.pricing_plan_create, name='pricing_plan_create'),
    path('pricing-plans/<int:pk>/edit/', views.pricing_plan_edit, name='pricing_plan_edit'),
    path('pricing-plans/<int:pk>/delete/', views.pricing_plan_delete, name='pricing_plan_delete'),

    # Subscriptions (Admin)
    path('subscriptions/', views.subscription_list, name='subscription_list'),
    path('subscriptions/<int:pk>/', views.subscription_detail, name='subscription_detail'),
    path('subscriptions/<int:pk>/cancel/', views.subscription_cancel_admin, name='subscription_cancel_admin'),
    path('subscriptions/<int:pk>/delete/', views.subscription_delete, name='subscription_delete'),

    # Download Analytics (Admin)
    path('download-history/', views.download_history_list, name='download_history_list'),
    path('download-stats/', views.download_stats, name='download_stats'),

    # Analytics
    path('analytics/', views.analytics, name='analytics'),

    # Media
    path('media/', views.media_library, name='media_library'),
    path('media/upload/', views.media_upload, name='media_upload'),
    path('media/<int:pk>/delete/', views.media_delete, name='media_delete'),
    path('media/folder/create/', views.media_folder_create, name='media_folder_create'),

    # Notifications
    path('notifications/', views.notification_list_admin, name='notification_list_admin'),
    path('notifications/create/', views.notification_create, name='notification_create'),
    path('notifications/<int:pk>/delete/', views.notification_delete, name='notification_delete'),

    # System Logs
    path('system-logs/', views.system_logs, name='system_logs'),
    path('system-logs/clear/', views.system_logs_clear, name='system_logs_clear'),

    # Backup & Restore
    path('backups/', views.backup_list, name='backup_list'),
    path('backups/create/', views.backup_create, name='backup_create'),
    path('backups/<int:pk>/restore/', views.backup_restore, name='backup_restore'),
    path('backups/<int:pk>/delete/', views.backup_delete, name='backup_delete'),

    # Roles & Permissions
    path('roles/', views.role_list, name='role_list'),
    path('roles/create/', views.role_create, name='role_create'),
    path('roles/<int:pk>/edit/', views.role_edit, name='role_edit'),
    path('roles/<int:pk>/delete/', views.role_delete, name='role_delete'),
    path('permissions/', views.permission_list, name='permission_list'),
    path('permissions/create/', views.permission_create, name='permission_create'),

    # Appearance
    path('appearance/', views.appearance, name='appearance'),

    # Export
    path('export/<str:model_name>/', views.export_data, name='export_data'),
]
