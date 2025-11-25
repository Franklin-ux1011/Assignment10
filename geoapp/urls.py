from django.urls import path
from . import views

urlpatterns = [
    path('', views.continent_form_view, name='continent_form'),
    path('search/', views.search_countries, name='search_countries'),
    path('history/', views.history_view, name='history'),
]
