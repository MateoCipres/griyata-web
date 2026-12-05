# Griyata Parfums

Catálogo web de Griyata Parfums: perfumes árabes originales, sellados de fábrica. Pedidos por WhatsApp.

- `index.html`: la página publicada (generada, no editar a mano).
- `fuente/plantilla.html`: el código de la página.
- `fuente/data.json`: perfumes, precios y notas.
- `fuente/fotos/`, `fuente/logo.png`: imágenes.

Para publicar un cambio: doble clic en `publicar.bat` (arma la página, guarda y sube a GitHub).

## Actualización automática

La página se actualiza sola desde la planilla de Google (hojas publicadas "Catálogo" y "Fotos", nunca "Stock").
GitHub corre `actualizar.py` cada 15 minutos (`.github/workflows/actualizar.yml`): lee la planilla, baja las fotos nuevas, arma la página y la publica si algo cambió.
Para forzarlo: pestaña Actions → "Actualizar desde la planilla" → Run workflow.

## Ficha de cada perfume

Al tocar un perfume se abre su ficha en `?perfume=<nombre-en-minúsculas-con-guiones>`.
Los datos salen de la hoja "Fotos": columnas H a L (Notas de salida, Notas de corazón, Notas de fondo, Descripción y Acordes, separados por comas; los acordes, hasta 5, del más fuerte al más suave). Lo que esté vacío no se muestra.

`armar.py` también crea `perfume/<nombre>.html` y `perfume/<nombre>.jpg`: es el link que se comparte, con su propia vista previa en WhatsApp e Instagram, y lleva a la ficha. Las páginas de perfumes que salen del catálogo no se borran, así los links ya compartidos siguen andando (muestran "no disponible").
