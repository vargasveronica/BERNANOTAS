
from django.urls import path
from . import auth_views

urlpatterns = [
    path("sesion/", auth_views.verificar_sesion, name="verificar_sesion"),
    path("login/", auth_views.iniciar_sesion, name="iniciar_sesion"),
    path("logout/", auth_views.cerrar_sesion, name="cerrar_sesion"),
]
