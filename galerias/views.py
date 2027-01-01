from django.db.models import Prefetch
from django.urls import reverse
from django.views.generic import DetailView, ListView
from .models import Galeria, ImagenGaleria


class GaleriasView(ListView):
    """Listado parcial HTMX de galerías públicas (opcionalmente filtrable)."""

    model = Galeria
    template_name = "galerias/componentes/_listaGalerias.html"
    context_object_name = "galerias"

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        filtrable = request.GET.get("filtrable", self.kwargs.get("filtrable", "no"))
        self.filtrable = filtrable if filtrable in ("si", "no") else "no"

        valor_numero = request.GET.get("numero", self.kwargs.get("numero"))
        self.numero_galerias = None
        if valor_numero is not None:
            try:
                limite = int(valor_numero)
                if limite > 0:
                    self.numero_galerias = limite
            except (ValueError, TypeError):
                self.numero_galerias = None

    def get_queryset(self):
        imagenes_visibles = Prefetch(
            "imagenes",
            queryset=ImagenGaleria.objects.filter(visible=True).order_by("orden", "-fecha_subida"),
            to_attr="imagenes_visibles",
        )
        qs = (
            super()
            .get_queryset()
            .filter(publicada=True)
            .prefetch_related(imagenes_visibles)
            .order_by("-fecha_creacion")
        )
        if self.numero_galerias is not None:
            return qs[: self.numero_galerias]
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filtrable"] = self.filtrable
        return context


class GaleriasPaginaView(ListView):
    """Página principal de galerías con barra de filtrado por categoría y búsqueda."""

    model = Galeria
    template_name = "galerias/galerias.html"
    context_object_name = "galerias"

    def get_queryset(self):
        return super().get_queryset().filter(publicada=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        model_cls = self.model if self.model is not None else self.get_queryset().model
        context["categorias"] = [
            tupla[0] for tupla in getattr(model_cls, "CATEGORIA_CHOICES")
        ]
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
                "titulo": img.titulo or str(self.object),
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
            {"label": str(self.object), "url": None},
        ]
        return context
