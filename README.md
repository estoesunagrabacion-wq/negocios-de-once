# Negocios de Once

Guía de comercios del barrio de Once (Balvanera, Buenos Aires) organizada por rubros. Se elige un rubro con los botones de arriba y los negocios aparecen en el mapa. Al tocar uno se ven la dirección, el horario, el teléfono, la web y algunas notas, con un botón para abrirlo en Google Maps.

Rubros por ahora: camping, electrónica, bazar, ferretería, ropa, juguetería, librería, telas y mercería, calzado, cotillón, importados y artículos para artesanos.

- Buscador por nombre, calle o producto y filtro por venta mayorista o minorista.

## Cómo verla

Con GitHub Pages activado (Settings → Pages → «Deploy from a branch», rama `main`, carpeta `/ (root)`), queda en:

https://estoesunagrabacion-wq.github.io/negocios-de-once/

También funciona abriendo `index.html` en el navegador.

## Cómo agregar o corregir negocios

Todo está en `index.html`, al principio del script:

- `R` es la lista de rubros: clave, nombre y color.
- `B` es la lista de negocios. Cada uno lleva `r` (rubro), `n` (nombre), `a` (dirección), `lat` y `lng` (coordenadas), `h` (horario), `t` (teléfono), `w` (web, si tiene) y `x` (notas).

Para sumar un rubro nuevo alcanza con agregar una línea en `R` y sus negocios en `B`: el botón aparece solo.

## Datos

Los datos se juntaron en diciembre de 2026 a partir de Google Maps y de búsquedas web. Horarios y teléfonos pueden cambiar: conviene confirmar antes de ir. El mapa usa [Leaflet](https://leafletjs.com) y los mapas de [OpenStreetMap](https://www.openstreetmap.org).

## Instalar en el celular

La versión de GitHub Pages se puede instalar como app:

- **Android (Chrome):** aparece el botón «Instalar app» abajo a la derecha, o en el menú ⋮ → «Instalar aplicación».
- **iPhone (Safari):** Compartir → «Agregar a inicio».

Una vez abierta, funciona sin conexión (las fichas y el buscador; el mapa muestra las zonas ya vistas).

Leaflet 1.9.4 está incluido en `vendor/leaflet` (licencia BSD-2).

## Funciones

- **Abierto ahora:** cada ficha dice si el local está abierto (hora de Buenos Aires) y cuándo abre; filtro para ver solo los abiertos. Tiene en cuenta los feriados nacionales.
- **Mi lista:** con la estrella armás una lista de compras; la app arma el recorrido a pie más corto desde la estación Once (o desde donde estés) y se puede mandar por WhatsApp.
- **Compartir:** cada negocio tiene su link (`#n=nombre`) y cada lista también (`#lista=a,b,c`).
- **Etiquetas y filtros:** compra mínima, medios de pago, envíos; filtros «Sin compra mínima», «Hace envíos», «Acepta tarjeta».
- **Cerca mío:** usa la ubicación del celular para ordenar por cercanía.
- **Avisar cambios:** cada ficha tiene un link para reportar datos desactualizados (abre un issue en este repositorio).
- **Galerías por dentro:** qué hay en cada galería (Central Once, La Saladita, Punto Once, Megacompras, Pasteur, La Paz), cómo se compra y qué conviene saber.
- **Cómo ir a Once:** subte, tren y colectivos, dónde estacionar, cajeros, dónde comer, baños y consejos.
- **Imprimir:** versión en blanco y negro para impresora láser, con el plano numerado y una lista compacta (tu recorrido, lo que estás viendo o la guía completa por rubro).
- **Dónde comer:** 25 restaurantes, bares y lugares al paso con precio orientativo ($, $$ o $$$ por persona) y filtro por precio.
- **Computación y videojuegos:** consolas, juegos, periféricos, insumos y service de consolas, PC e impresoras.
- **Packaging y Marroquinería:** cajas, bolsas, embalaje y perchas; carteras, mochilas y valijas.
- **Calles especializadas:** qué se vende en cada calle, con su tramo marcado en el mapa y filtro combinable con los rubros.
- **Recorridos armados:** ocho listas temáticas (cumpleaños infantil, vuelta al cole, emprendimiento, encuadernación y papel, juguetes por mayor, lencería, Navidad, bijou) con el camino a pie calculado.

La fuente de la app y las instrucciones para rearmarla están en [`fuente/`](fuente/LEEME.md).
