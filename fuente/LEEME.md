# Fuente de la app

La app se arma a partir de estos archivos:

- `data.js`: los rubros (`R`) y los negocios (`B`). Cada negocio es un objeto con:
  - `r`: rubro
  - `n`: nombre
  - `a`: dirección
  - `lat` y `lng`: coordenadas
  - `h`: horario, en el formato «Lun a vie 9 a 18 · sáb 9 a 13»
  - `t`: teléfono
  - `wa`: WhatsApp
  - `w`: web
  - `ig`: Instagram
  - `m`: tipo de venta (`mayor`, `ambos` o `menor`)
  - `x`: resumen
  - Campos opcionales: `min` (compra mínima), `sm` (sin mínimo), `env` (envíos), `pay` (medios de pago), `dud` (aviso «A confirmar»), `pr` (precio, solo en «Dónde comer») y `ref` (precio de referencia).
- `template.html`: la interfaz.
- `basemap.js` y `svgmap.js`: el plano dibujado que usa la versión del artefacto.
- `build.py`: arma `../index.html` (la versión de GitHub Pages, con Leaflet) y `salida/artefacto.html` (la versión del artefacto).
- `icons.py`: regenera los íconos y la imagen para compartir en `../icons/`. Necesita Playwright y Chrome.

## Cómo rearmar

```
python3 fuente/build.py
python3 fuente/icons.py   # solo si cambió la cantidad de negocios o rubros
```

Después de cada versión hay que subir el número de caché en `sw.js` (`once-vN`), para que la app instalada en el celular baje los cambios.

## Revisión periódica

Una tarea programada revisa la guía una vez por mes. Para cada negocio:

- Lo busca en Google Maps.
- Si figura como cerrado definitivamente, se mudó o las reseñas recientes dicen que cerró, lo marca con `dud` o lo saca.
- Actualiza los horarios y teléfonos que cambiaron.

Al terminar actualiza la fecha de «Datos revisados» en `template.html`, rearma la app, sube el caché, publica en GitHub y deja un informe de lo que cambió.

## Plano del artefacto

El plano dibujado (`basemap.js`) se genera con `python3 plano.py` (necesita `shapely`) a partir de `calles_once.json`, un recorte del callejero oficial del Gobierno de la Ciudad (Buenos Aires Data, «Calles», licencia CC BY 2.5 Argentina). Para cambiar lugares de referencia, estaciones o el encuadre, editá `plano.py` y volvé a correrlo antes de `build.py`.

## Candidatos pendientes

`candidatos_pendientes.json` guarda comercios de Once que figuran en Overture Maps (datos abiertos) y todavía no están en la guía ni fueron verificados en Google Maps. Sirve como punto de partida para próximas revisiones: verificar cada uno antes de agregarlo.
