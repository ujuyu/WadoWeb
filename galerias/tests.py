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
        galeria = Galeria.objects.create(titulo="Orgullo 2026", descripcion="Fotos del desfile")
        self.assertEqual(galeria.slug, "orgullo-2026")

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

    def test_listado_y_detalle_galerias_y_navbar(self):
        publica = Galeria.objects.create(titulo="Galería Pública", publicada=True)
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

        url_listado = reverse("galerias:galerias")
        respuesta = self.client.get(url_listado)
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Galería Pública")
        self.assertNotContains(respuesta, "Galería Oculta")
        self.assertContains(respuesta, f'href="{url_listado}"')

        detalle = self.client.get(publica.get_absolute_url())
        self.assertEqual(detalle.status_code, 200)
        self.assertContains(detalle, "Visible")
        self.assertNotContains(detalle, "No visible")

        detalle_oculta = self.client.get(oculta.get_absolute_url())
        self.assertEqual(detalle_oculta.status_code, 404)
