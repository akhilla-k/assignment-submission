from django.urls import path
from . import views

urlpatterns = [
    # Root / home
    path('', views.home_view, name='home'),
    # Authentication
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboard
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('profile/complete/', views.complete_profile, name='complete_profile'),
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('teacher/dashboard/', views.teacher_dashboard, name='teacher_dashboard'),
    
    # Assignments
    path('assignment/create/', views.assignment_create, name='assignment_create'),
    path('assignment/<int:assignment_id>/', views.assignment_detail, name='assignment_detail'),
    path('assignment/<int:assignment_id>/submit/', views.submit_assignment, name='submit_assignment'),
    
    # Submissions & Grading
    path('assignment/<int:assignment_id>/submissions/', views.submission_list, name='submission_list'),
    path('submission/<int:submission_id>/grade/', views.grade_submission, name='grade_submission'),
]