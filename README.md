# podcast

## Páginas generadas

Al añadir un episodio a `episodios/data.json` incluye `slug` e `invitado` (y `invitado_slug` si tiene ficha en `invitados.json`), y ejecuta:

    python3 tools/generar.py

Crea las páginas de `/episodios/`, `/invitados/`, `/temas/` y `/colaboraciones/`, el sitemap y los enlaces de los artículos.
