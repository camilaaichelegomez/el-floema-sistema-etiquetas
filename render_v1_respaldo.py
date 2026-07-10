#!/usr/bin/env python3
"""
Generador de etiquetas El Floema.

Uso:
    python3 render.py                 -> genera todas las etiquetas de products.json
    python3 render.py savia-limpieza  -> genera solo la etiqueta con ese "id"

Salidas en ./output/<id>.pdf (listo para imprenta) y ./output/<id>.png (vista previa).

Para agregar un producto nuevo: copia un bloque en products.json y cambia los
campos. Los campos width_mm/height_mm definen el tamano fisico real de la
etiqueta -- la tipografia se reescala automaticamente.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
TEMPLATE_NAME = "template.html.j2"
DATA_FILE = BASE_DIR / "products.json"
OUTPUT_DIR = Path(os.environ.get("LABEL_OUTPUT_DIR", str(BASE_DIR / "output")))

# Los tamaños de fuente en BASE_SIZES son absolutos (pt reales de impresión).
# No se auto-escalan con el tamaño de la etiqueta: si un producto necesita
# texto más grande/chico, se ajusta con el campo opcional "font_scale" en
# products.json (1.0 = normal, 0.9 = 10% más chico, etc.)

BASE_SIZES = {
    "small_title_size": 8.0,
    "body_size": 6.6,
    "small_body_size": 5.1,
    "brand_size": 8.5,
    "title_size": 15.0,
    "subtitle_size": 7.6,
    "size_tag_size": 9.0,
    "tiny_size": 4.5,
    "logo_size_mm": 10.5,
}

COL_FR = {"left": 0.95, "center": 1.35, "right": 1.0}


def compute_layout(width_mm, height_mm, font_scale=1.0):
    sizes = {k: (round(v * font_scale, 2) if k != "logo_size_mm" else round(v * font_scale, 1))
             for k, v in BASE_SIZES.items()}

    content_left = 5.0
    content_width = width_mm - 10.0
    gap = 3.0
    total = COL_FR["left"] + COL_FR["center"] + COL_FR["right"]
    available = content_width - 2 * gap
    col_l_w = available * (COL_FR["left"] / total)
    col_c_w = available * (COL_FR["center"] / total)
    col_left_mm = content_left + col_l_w + gap / 2
    col_right_mm = content_left + col_l_w + gap + col_c_w + gap / 2

    return {
        "width_mm": width_mm,
        "height_mm": height_mm,
        "col_left_fr": COL_FR["left"],
        "col_center_fr": COL_FR["center"],
        "col_right_fr": COL_FR["right"],
        "col_left_mm": round(col_left_mm, 2),
        "col_right_mm": round(col_right_mm, 2),
        **sizes,
    }


def render_product(env, product, out_dir):
    ctx = dict(product)
    ctx.setdefault("subtitle", "")
    ctx.setdefault("category_line", "")
    ctx.setdefault("storage_note", "")
    ctx.setdefault("ingredientes", "")
    ctx.setdefault("advertencias", "")
    ctx.setdefault("vencimiento", "")
    ctx["assets_dir"] = ASSETS_DIR.as_uri()

    width_mm = product.get("width_mm", 140)
    height_mm = product.get("height_mm", 60)
    font_scale = product.get("font_scale", 1.0)
    ctx.update(compute_layout(width_mm, height_mm, font_scale))

    template = env.get_template(TEMPLATE_NAME)
    html_str = template.render(**ctx)

    out_dir.mkdir(parents=True, exist_ok=True)
    html_path = out_dir / f"{product['id']}.html"
    pdf_path = out_dir / f"{product['id']}.pdf"
    png_path = out_dir / f"{product['id']}.png"

    html_path.write_text(html_str, encoding="utf-8")

    HTML(filename=str(html_path)).write_pdf(str(pdf_path))

    dpi = "300"
    subprocess.run(
        ["pdftocairo", "-png", "-r", dpi, "-singlefile", str(pdf_path), str(png_path.with_suffix(""))],
        check=True,
    )
    print(f"OK  {product['id']}  ->  {pdf_path.name}, {png_path.name}")


def main():
    products = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    filter_id = sys.argv[1] if len(sys.argv) > 1 else None
    if filter_id:
        products = [p for p in products if p["id"] == filter_id]
        if not products:
            print(f"No se encontro el producto con id '{filter_id}'")
            sys.exit(1)

    env = Environment(loader=FileSystemLoader(str(BASE_DIR)))
    for product in products:
        render_product(env, product, OUTPUT_DIR)


if __name__ == "__main__":
    main()
