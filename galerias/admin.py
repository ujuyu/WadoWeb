from django.contrib import admin
from .models import Galeria, ImagenGaleria


class ImagenGaleriaInline(admin.TabularInline):
    """Permite añadir y ordenar imágenes directamente desde la ficha de cada galería."""

    model = ImagenGaleria
    extra = 1
    fields = ("imagen", "titulo", "descripcion", "orden", "visible", "subida_por")


@admin.register(Galeria)
class GaleriaAdmin(admin.ModelAdmin):
    list_display = ("__str__", "categoria", "publicada", "fecha_creacion", "autor", "total_imagenes")
    list_filter = ("categoria", "publicada", "fecha_creacion")
    search_fields = ("titulo", "descripcion")
    prepopulated_fields = {"slug": ("titulo",)}
    inlines = [ImagenGaleriaInline]

    @admin.display(description="Imágenes")
    def total_imagenes(self, obj):
        return obj.imagenes.count()

    def save_model(self, request, obj, form, change):
        if not obj.autor_id:
            obj.autor = request.user
        super().save_model(request, obj, form, change)

    def save_formset(self, request, form, formset, change):
        instances = formset.save(commit=False)
        for instance in instances:
            if isinstance(instance, ImagenGaleria) and not instance.subida_por_id:
                instance.subida_por = request.user
            instance.save()
        for obj in formset.deleted_objects:
            obj.delete()
        formset.save_m2m()


@admin.register(ImagenGaleria)
class ImagenGaleriaAdmin(admin.ModelAdmin):
    list_display = ("__str__", "galeria", "orden", "visible", "fecha_subida", "subida_por")
    list_filter = ("visible", "galeria", "fecha_subida")
    search_fields = ("titulo", "descripcion", "galeria__titulo")
    list_editable = ("orden", "visible")

    def save_model(self, request, obj, form, change):
        if not obj.subida_por_id:
            obj.subida_por = request.user
        super().save_model(request, obj, form, change)
