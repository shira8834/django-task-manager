
from django.urls import path, re_path
from django.contrib.auth import  views as auth_views
from .views import register, home, login, add_task, delete_task, assign_to_me, mark_as_finished, edit_task, \
      aaa, personal_area

urlpatterns = [
    # path("",views.index),
    path('register/', register, name='register'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('login/', login,name='login'),
    path('personalarea/', personal_area, name='personal_area'),
    path('home/', home, name='home'),

    path('task/add/', add_task, name='add_task'),
    path('task/delete/<int:task_id>/',delete_task, name='delete_task'),
    path('task/assign/<int:task_id>/', assign_to_me, name='assign_to_me'),
    path('task/finished/<int:task_id>/', mark_as_finished, name='mark_as_finished'),
    path('task/edit/<int:task_id>/', edit_task, name='edit_task'),
    path('aaa/',aaa, name='aaa'),
    path('',aaa, name='aaa'),
]
