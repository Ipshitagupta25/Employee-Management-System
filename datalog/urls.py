from django.urls import path
from . import views

urlpatterns = [

    path('', views.log_list, name='log_list'),

    path('add/', views.add_log, name='add_log'),

    path('edit/<int:id>/', views.edit_log, name='edit_log'),

    path('delete/<int:id>/', views.delete_log, name='delete_log'),

]