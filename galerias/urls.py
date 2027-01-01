from django.urls import path
from .views import GaleriasPaginaView, GaleriaDetailView, GaleriasView

app_name = "galerias"

# 1. Rutas que se mostrarán en la navegación pública
NAVEGACION_URLS = [
    path('', GaleriasPaginaView.as_view(), name='galerias'),
    path('<slug:slug>/', GaleriaDetailView.as_view(), name='galeria_detalle'),
]

# 2. Rutas exclusivas para peticiones interactivas / HTMX (ocultas del menú)
HTMX_URLS = [
    path('htmx/ultimas/', GaleriasView.as_view(), name='htmx_ultimas_galerias'),
]

urlpatterns = NAVEGACION_URLS + HTMX_URLS
