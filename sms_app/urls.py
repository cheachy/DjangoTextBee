from django.urls import path

from . import views

app_name = 'sms_app'

urlpatterns = [
    path('', views.compose, name='compose'),
    path('history/', views.history, name='history'),
    path('contacts/', views.contacts, name='contacts'),
    path('contacts/<int:pk>/delete/', views.delete_contact, name='delete_contact'),
    path('contacts/<int:pk>/edit/', views.edit_contact, name='edit_contact'),
]
