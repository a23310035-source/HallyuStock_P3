# HallyuStock — Actividad integradora del Tercer Parcial

Emmanuel Mendoza Guzmán · 23310035 · Análisis de Datos · CETI Plantel Tonalá

Pregunta de análisis: ¿qué temas concentran los comentarios de los clientes, se pueden clasificar automáticamente las fotos de productos y los comandos de voz del punto de venta, y cuántas unidades venderá la tienda en noviembre de 2026?

## Ejecutar

```bash
pip install -r requirements.txt
cd notebooks
jupyter notebook HallyuStock_P3.ipynb      # Kernel -> Restart & Run All
```

Si existe `data/ventas_transacciones.csv` con las ventas reales, el generador lo usa para la serie de tiempo.

## Estructura

- `notebooks/HallyuStock_P3.ipynb`: fases 5.1 a 7.5 con celdas Markdown
- `src/generar_datos_p3.py`: comentarios de clientes, serie diaria y calendario de eventos
- `datalake/raw | processed | curated` + `catalogo_datos.csv/.json`
- `docs/`: figuras, capturas, diagramas y el notebook exportado a HTML
