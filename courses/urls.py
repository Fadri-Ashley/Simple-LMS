from django.urls import path
from . import views

urlpatterns = [
path('', views.course_list, name='course_list'),
    path('search/', views.search_course, name='search_course'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile, name='profile'),

    # Instructor routes
    path('instructor/', views.instructor_panel, name='instructor_panel'),
    path('instructor/course/add/', views.add_course, name='add_course'),
    path('instructor/<int:course_id>/content/add/', views.add_content, name='add_content'),

    path('<int:pk>/', views.course_detail, name='course_detail'),
    path('<int:pk>/enroll/', views.enroll_course, name='enroll_course'),
    path('<int:course_id>/content/<int:content_id>/', views.content_detail, name='content_detail'),

    # Certificate
    path('<int:pk>/certificate/', views.course_certificate, name='course_certificate'),
]
