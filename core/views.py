from django.views.generic import ListView
from .models import Carrousel, RotuloAviso

class IndexView(ListView):
    model = Carrousel # Contenido del carrousel principal
    template_name = "core/index.html"
    context_object_name = "carrouseles"  # Variable limpia para el template

    def get_queryset(self):
        # Buena práctica: Filtrar solo elementos activos y optimizar la consulta
        return Carrousel.objects.filter(activo=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["rotulo"] = RotuloAviso.objects.first()
        return context
