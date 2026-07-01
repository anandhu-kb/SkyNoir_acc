from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('tracker/', views.tracker, name='tracker'),
    path('export-csv/', views.export_csv, name='export_csv'),
    path('login/', auth_views.LoginView.as_view(template_name='core/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    
    path('guests/', views.guest_list, name='guest_list'),
    path('guests/add/', views.guest_create, name='guest_create'),
    path('guests/<int:pk>/edit/', views.guest_update, name='guest_update'),
    path('guests/<int:pk>/delete/', views.guest_delete, name='guest_delete'),
    
    path('expenses/', views.expense_list, name='expense_list'),
    path('expenses/add/', views.expense_create, name='expense_create'),
    path('expenses/<int:pk>/edit/', views.expense_update, name='expense_update'),
    path('expenses/<int:pk>/delete/', views.expense_delete, name='expense_delete'),
    
    path('expense-types/', views.expense_type_list, name='expense_type_list'),
    path('expense-types/add/', views.expense_type_create, name='expense_type_create'),
    path('expense-types/<int:pk>/edit/', views.expense_type_update, name='expense_type_update'),
    path('expense-types/<int:pk>/delete/', views.expense_type_delete, name='expense_type_delete'),
    
    path('users/', views.user_list, name='user_list'),
    path('users/add/', views.user_create, name='user_create'),
    path('users/<int:pk>/edit/', views.user_update, name='user_update'),
    path('users/<int:pk>/delete/', views.user_delete, name='user_delete'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),

    path('income/', views.income_list, name='income_list'),
    path('income/add/', views.income_create, name='income_create'),
    path('income/<int:pk>/edit/', views.income_update, name='income_update'),
    path('income/<int:pk>/delete/', views.income_delete, name='income_delete'),

    path('notes/', views.note_list, name='note_list'),
    path('notes/add/', views.note_create, name='note_create'),
    path('notes/<int:pk>/edit/', views.note_update, name='note_update'),
    path('notes/<int:pk>/delete/', views.note_delete, name='note_delete'),

    path('targets/', views.target_list, name='target_list'),
    path('targets/add/', views.target_create, name='target_create'),
    path('targets/<int:pk>/edit/', views.target_update, name='target_update'),
    path('targets/<int:pk>/delete/', views.target_delete, name='target_delete'),
]
