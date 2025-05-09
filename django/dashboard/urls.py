from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('health/', views.health, name='health'),
    path('wallet/', views.wallet, name='wallet'),
    path('explorer/', views.explorer, name='explorer'),
    path('mempool/', views.mempool, name='mempool'),
]
