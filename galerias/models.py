from django.contrib.auth import get_user_model
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

User = get_user_model()


def rutaImagenGaleria(instance, filename):
    """Devuelve la ruta de guardado dentro de media/galerias/<slug-de-la-galeria>/<archivo>."""
    galeria = instance.galeria
    carpeta = slugify(galeria.slug or galeria.titulo) or f"galeria-{galeria.pk or 'nueva'}"
    return f"galerias/{carpeta}/{filename}"


class Galeria(models.Model):
    """Álbum o colección de imágenes administrado por el equipo del sitio."""

    CATEGORIA_CHOICES = [
        ("Eventos", "Eventos"),
        ("Jornadas", "Jornadas"),
        ("Talleres", "Talleres"),
        ("Proyectos", "Proyectos"),
        ("Otros", "Otros"),
    ]

    titulo = models.CharField(max_length=200, blank=True, verbose_name="Título")
    slug = models.SlugField(max_length=200, unique=True, blank=True, verbose_name="Slug (URL)")
    descripcion = models.TextField(blank=True, verbose_name="Descripción")
    categoria = models.CharField(
        max_length=30,
        choices=CATEGORIA_CHOICES,
        default="Eventos",
        verbose_name="Categoría",
    )
    imagen_portada = models.ImageField(
        upload_to="galerias/portadas/%Y/%m/",
        null=True,
        verbose_name="Imagen de portada",
    )
    fecha_creacion = models.DateTimeField(default=timezone.now, verbose_name="Fecha de creación")
    publicada = models.BooleanField(default=True, verbose_name="Visible al público")
    autor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="galerias",
        verbose_name="Creada por",
    )

    class Meta:
        verbose_name = "Galería"
        verbose_name_plural = "Galerías"
        ordering = ["-fecha_creacion"]
        indexes = [
            models.Index(fields=["-fecha_creacion", "publicada"]),
        ]

    def _generar_slug_unico(self):
        base_slug = slugify(self.titulo) or "galeria"
        candidato = base_slug
        contador = 1
        while Galeria.objects.filter(slug=candidato).exclude(pk=self.pk).exists():
            contador += 1
            candidato = f"{base_slug}-{contador}"
        return candidato

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._generar_slug_unico()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.titulo or f"Galería #{self.pk or 'nueva'}"

    def get_absolute_url(self):
        return reverse("galerias:galeria_detalle", kwargs={"slug": self.slug})


class ImagenGaleria(models.Model):
    """Imagen individual perteneciente a una Galeria (relación many-to-one)."""

    galeria = models.ForeignKey(
        Galeria,
        on_delete=models.CASCADE,
        related_name="imagenes",
        verbose_name="Galería",
    )
    titulo = models.CharField(max_length=200, blank=True, verbose_name="Título")
    descripcion = models.TextField(max_length=500, blank=True, verbose_name="Descripción")
    imagen = models.ImageField(upload_to=rutaImagenGaleria, verbose_name="Imagen")
    orden = models.PositiveIntegerField(default=0, verbose_name="Orden")
    fecha_subida = models.DateTimeField(default=timezone.now, verbose_name="Fecha de subida")
    subida_por = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="imagenes_galeria",
        verbose_name="Subida por",
    )
    visible = models.BooleanField(default=True, verbose_name="Visible al público")

    class Meta:
        verbose_name = "Imagen de galería"
        verbose_name_plural = "Imágenes de galería"
        ordering = ["orden", "-fecha_subida"]

    def __str__(self):
        etiqueta = self.titulo or f"Imagen #{self.pk or 'nueva'}"
        return f"{etiqueta} ({self.galeria.titulo})"
