from django.urls import path
from . import views

app_name = 'digizilla'

urlpatterns = [
    # Dashboard
    path('', views.dashboard, name='dashboard'),
    
    # Employee URLs
    path('employees/', views.EmployeeListView.as_view(), name='employee_list'),
    path('employees/kanban/', views.EmployeeKanbanView.as_view(), name='employee_kanban'),
    path('employees/create/', views.EmployeeCreateView.as_view(), name='employee_create'),
    path('employee/<int:pk>/', views.EmployeeDetailView.as_view(), name='employee_detail'),
    path('employee/<int:pk>/edit/', views.EmployeeUpdateView.as_view(), name='employee_update'),
    path('employee/<int:pk>/delete/', views.EmployeeDeleteView.as_view(), name='employee_delete'),
    
    # PDF Report
    path('employee/<int:pk>/pdf/', views.employee_pdf_report, name='employee_pdf'),
    
    # AJAX endpoints
    path('employee/<int:pk>/logs/', views.get_change_logs, name='employee_logs'),
]
