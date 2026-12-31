from django.db.models import Prefetch
from django.urls import reverse
from django.views.generic import DetailView, ListView
from .models import Galeria, ImagenGaleria


class GaleriasPaginaView(ListView):
    """Listado público de galerías de imágenes."""

    model = Galeria
    template_name = "galerias/galerias.html"
    context_object_name = "galerias"

    def get_queryset(self):
        imagenes_visibles = Prefetch(
            "imagenes",
            queryset=ImagenGaleria.objects.filter(visible=True).order_by("orden", "-fecha_subida"),
            to_attr="imagenes_visibles",
        )
        return (
            super()
            .get_queryset()
            .filter(publicada=True)
            .prefetch_related(imagenes_visibles)
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["breadcrumbs"] = [
            {"label": "Galerías", "url": None},
        ]
        return context


class GaleriaDetailView(DetailView):
    """Vista de detalle de una galería con todas sus imágenes visibles."""

    model = Galeria
    template_name = "galerias/detalleGaleria.html"
    context_object_name = "galeria"

    def get_queryset(self):
        imagenes_visibles = Prefetch(
            "imagenes",
            queryset=ImagenGaleria.objects.filter(visible=True).select_related("subida_por").order_by("orden", "-fecha_subida"),
            to_attr="imagenes_visibles",
        )
        return (
            super()
            .get_queryset()
            .filter(publicada=True)
            .select_related("autor")
            .prefetch_related(imagenes_visibles)
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        imagenes = getattr(self.object, "imagenes_visibles", [])
        context["imagenes"] = imagenes
        context["imagenes_json"] = [
            {
                "url": img.imagen.url,
                "titulo": img.titulo or self.object.titulo,
                "descripcion": img.descripcion,
                "autor": (
                    img.subida_por.get_full_name() or img.subida_por.username
                ) if img.subida_por else "",
            }
            for img in imagenes
            if img.imagen
        ]
        context["breadcrumbs"] = [
            {"label": "Galerías", "url": reverse("galerias:galerias")},
            {"label": self.object.titulo, "url": None},
        ]
        return context
