import tempfile
from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import Galeria, ImagenGaleria


def crear_imagen_prueba(nombre="foto.png"):
    buffer = BytesIO()
    Image.new("RGB", (10, 10), color=(255, 0, 0)).save(buffer, format="PNG")
    return SimpleUploadedFile(nombre, buffer.getvalue(), content_type="image/png")


class GaleriasTests(TestCase):
    def setUp(self):
        self.temp_media = tempfile.TemporaryDirectory()
        self.override = override_settings(MEDIA_ROOT=self.temp_media.name)
        self.override.enable()

    def tearDown(self):
        self.override.disable()
        self.temp_media.cleanup()

    def test_relacion_many_to_one_y_slug_automatico(self):
        galeria = Galeria.objects.create(
            titulo="Orgullo 2026",
            descripcion="Fotos del desfile",
            categoria="Jornadas",
        )
        self.assertEqual(galeria.slug, "orgullo-2026")
        self.assertEqual(galeria.categoria, "Jornadas")

        img1 = ImagenGaleria.objects.create(
            galeria=galeria,
            titulo="Foto 1",
            imagen=crear_imagen_prueba("foto1.png"),
            orden=1,
        )
        img2 = ImagenGaleria.objects.create(
            galeria=galeria,
            titulo="Foto 2",
            imagen=crear_imagen_prueba("foto2.png"),
            orden=2,
        )

        self.assertEqual(galeria.imagenes.count(), 2)
        self.assertEqual(list(galeria.imagenes.all()), [img1, img2])
        self.assertEqual(img1.galeria, galeria)

    def test_pagina_listado_filtrable_y_detalle(self):
        publica = Galeria.objects.create(
            titulo="Galería Pública",
            descripcion="Descripción de prueba",
            categoria="Talleres",
            imagen_portada=crear_imagen_prueba("portada.png"),
            publicada=True,
        )
        sin_titulo = Galeria.objects.create(
            titulo="",
            categoria="Proyectos",
            imagen_portada=crear_imagen_prueba("portada2.png"),
            publicada=True,
        )
        oculta = Galeria.objects.create(titulo="Galería Oculta", publicada=False)

        ImagenGaleria.objects.create(
            galeria=publica,
            titulo="Visible",
            imagen=crear_imagen_prueba("visible.png"),
            visible=True,
        )
        ImagenGaleria.objects.create(
            galeria=publica,
            titulo="No visible",
            imagen=crear_imagen_prueba("oculta.png"),
            visible=False,
        )

        # Página principal de galerías con _listadoFiltrable.html
        url_listado = reverse("galerias:galerias")
        url_htmx = reverse("galerias:htmx_ultimas_galerias")
        respuesta = self.client.get(url_listado)
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, f'href="{url_listado}"')
        self.assertContains(respuesta, f'hx-get="{url_htmx}?filtrable=si"')
        self.assertContains(respuesta, "galerias-grid")
        for categoria, _ in Galeria.CATEGORIA_CHOICES:
            self.assertContains(respuesta, categoria)

        # Listado parcial HTMX filtrable
        resp_htmx = self.client.get(f"{url_htmx}?filtrable=si")
        self.assertEqual(resp_htmx.status_code, 200)
        self.assertContains(resp_htmx, "Galería Pública")
        self.assertContains(resp_htmx, f'href="{publica.get_absolute_url()}"')
        self.assertContains(resp_htmx, f'href="{sin_titulo.get_absolute_url()}"')
        self.assertContains(resp_htmx, "cat: 'Talleres'")
        self.assertContains(resp_htmx, "coincide(cat, texto)")
        self.assertContains(resp_htmx, "galeria-card")
        self.assertContains(resp_htmx, "w-full h-auto block")
        # El gradiente solo aparece una vez (para la galería con título, no para sin_titulo)
        self.assertContains(resp_htmx, "bg-linear-to-t", count=1)
        self.assertNotContains(resp_htmx, "Galería Oculta")

        # Parámetro opcional numero
        resp_limitado = self.client.get(f"{url_htmx}?numero=1")
        self.assertEqual(resp_limitado.status_code, 200)
        self.assertContains(resp_limitado, "galeria-card", count=1)

        # Detalle público y oculto
        detalle = self.client.get(publica.get_absolute_url())
        self.assertEqual(detalle.status_code, 200)
        self.assertContains(detalle, "Visible")
        self.assertContains(detalle, "Talleres")
        self.assertNotContains(detalle, "No visible")

        detalle_oculta = self.client.get(oculta.get_absolute_url())
        self.assertEqual(detalle_oculta.status_code, 404)
