from django.urls import path
from . import views

app_name = 'surveys'

urlpatterns = [
    path('', views.index_view, name='index'),
    path('survey/<int:pk>/', views.survey_detail_view, name='survey_detail'),
    path('survey/<int:pk>/submit/', views.survey_submit_view, name='survey_submit'),
    path('thank-you/<int:response_pk>/', views.thank_you_view, name='thank_you'),
]
