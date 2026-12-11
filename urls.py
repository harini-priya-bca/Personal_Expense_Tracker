from django.contrib import admin
from django.urls import path
from expenses import views
from django.contrib.auth.views import LogoutView
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('monthly-report/', views.monthly_report, name='monthly_report'),
    path('budget/', views.budget_page, name='budget_page'),
    path('download-pdf/', views.download_expense_pdf, name='download_pdf'),
    path('download-income-pdf/', views.download_income_pdf, name='download_income_pdf'),
    path('add-expense/', views.add_expense, name='add_expense'),
    path('add-income/', views.add_income, name='add_income'),
    path('edit-expense/<int:expense_id>/', views.edit_expense, name='edit_expense'),
    path('delete-expense/<int:expense_id>/', views.delete_expense, name='delete_expense'),
    path('edit-income/<int:income_id>/', views.edit_income, name='edit_income'),
    path('delete-income/<int:income_id>/', views.delete_income, name='delete_income'),
    path('download-expense-excel/', views.download_expense_excel, name='download_expense_excel'),
    path('download-income-excel/', views.download_income_excel, name='download_income_excel'),
    path('download-summary-pdf/', views.download_summary_pdf, name='download_summary_pdf'),
    path('monthly-comparison/', views.monthly_comparison_report, name='monthly_comparison_report'),
    path('logout/', LogoutView.as_view(next_page='/'), name='logout'),
    path('register/', views.register, name='register'),
    path(
    'forgot-password/',
    auth_views.PasswordResetView.as_view(
        template_name='registration/forgot_password.html'
    ),
    name='password_reset'
),
    path(
    'forgot-password/done/',
    auth_views.PasswordResetDoneView.as_view(),
    name='password_reset_done'
),
    path(
    'reset/<uidb64>/<token>/',
    auth_views.PasswordResetConfirmView.as_view(),
    name='password_reset_confirm'
),
    path(
    'reset/done/',
    auth_views.PasswordResetCompleteView.as_view(),
    name='password_reset_complete'
),
]