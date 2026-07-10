# El Floema — Sistema de Etiquetas

Genera automáticamente las etiquetas de los productos de El Floema: un PDF listo para imprenta (tamaño físico real) y un PNG de vista previa en alta resolución, a partir de un archivo de texto simple con los datos de cada producto. Usa como fondo el arte ilustrado de grimorio de la marca (marcos dorados, follaje, gemas, emblema) y sobrepone el texto de cada producto sobre él.

## Cómo funciona

1. Los datos de cada producto (nombre, modo de uso, ingredientes INCI, advertencias, lote, vencimiento, etc.) se definen en `products.json`.
2. `template.html.j2` es la plantilla (Jinja2) que ubica cada bloque de texto sobre el arte de fondo (`assets/arte_fondo.png`), en zonas porcentuales (`.zone.left`, `.zone.center`, `.zone.right`).
3. `render.py` combina ambos y usa WeasyPrint para renderizar el HTML final a PDF y PNG.

La proporción de la etiqueta la define el arte de fondo (≈2.02:1); solo se especifica el ancho físico en mm (`width_mm`) y la altura se calcula sola. La tipografía escala automáticamente según el ancho.

## Requisitos

```bash
pip install jinja2 weasyprint --break-system-packages
```

También se necesita `pdftocairo` (incluido en `poppler-utils`).

## Uso

Desde esta carpeta:

```bash
python3 render.py                 # genera TODAS las etiquetas de products.json
python3 render.py savia-limpieza  # genera solo una, por su "id"
```

Los resultados quedan en `output/` (no incluido en este repositorio, se regenera):
- `<id>.pdf` — archivo para imprenta.
- `<id>.png` — vista previa en alta resolución (300 dpi).
- `<id>.html` — HTML intermedio, para inspeccionar en el navegador.

## Agregar o editar un producto

Se edita `products.json`. Campos disponibles: `id`, `product_name`, `subtitle`, `category_line`, `size`, `modo_uso`, `ingredientes`, `advertencias`, `storage_note`, `social`, `fabricante`, `lote`, `vencimiento`, `width_mm`, `font_scale`.

## Archivos

```
template.html.j2          <- plantilla actual (texto sobre el arte ilustrado)
products.json              <- productos y sus textos
render.py                  <- script que genera todo
assets/
  arte_fondo.png           <- arte ilustrado de grimorio (fondo completo)
  corner.svg, logo.svg      <- assets de una versión anterior (marco vectorial)
entrega/                    <- copias finales de las etiquetas entregadas
template_v1_respaldo.html.j2, render_v1_respaldo.py  <- versión anterior (respaldo)
```

## Ejemplos

Este repositorio incluye en `entrega/` las etiquetas finales generadas para dos productos reales de El Floema: **Savia de Limpieza** (limpiador facial) y **Crema Anti-Age Regeneradora**.
