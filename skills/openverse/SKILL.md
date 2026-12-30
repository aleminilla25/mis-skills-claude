---
name: openverse
description: Search and download openly licensed images AND audio (sound effects, music, field recordings) from Openverse, with ready-made attribution credits. Use when a video, website or app needs free sound effects, background music, ambience or CC-licensed photos, or when the user mentions Openverse. For images from many sources at once, image-well also covers Openverse.
---

# Openverse (imagenes y audio libres)

Script: `python3 <skill-dir>/scripts/openverse.py` (Windows: `python`). Solo libreria estandar.

```bash
# efectos de sonido cortos que permiten uso comercial, descargar 3
python3 scripts/openverse.py audio "church bells" --categoria sound_effect --max-duracion 20 --comercial --descargar 3 --salida public/sfx
# musica de fondo
python3 scripts/openverse.py audio "ambient piano" --categoria music --comercial
# fotos verticales para Reels/TikTok
python3 scripts/openverse.py imagen "crowd 1917" --orientacion tall --descargar 2 --salida public/fotos
```

Opciones: `-n` resultados, `--comercial`, `--modificable`, `--categoria`, `--orientacion tall|wide|square`,
`--max-duracion` segundos (audio), `--descargar K`, `--salida DIR`, `--json`.

## Reglas
- Busca en ingles: el indice tiene muchos mas resultados.
- Cada descarga deja un `.json` al lado con `credito`. Ponlo en la descripcion del video o en los creditos de la pagina:
  las licencias CC BY y CC BY-SA lo exigen. CC0 y dominio publico no, pero es buena practica.
- Para usar en redes con monetizacion o en un negocio, usa `--comercial`. Si se edita el audio o la imagen, `--modificable`.
- Revisa la licencia en `foreign_landing_url` antes de publicar: Openverse indexa, no garantiza.
- HTTP 429 = limite de busquedas. Sin registro el limite es bajo (y en la nube se comparte la IP). Con registro
  gratuito (https://api.openverse.org/v1/#tag/auth) define `OPENVERSE_CLIENT_ID` y `OPENVERSE_CLIENT_SECRET`;
  el script pide y guarda el token solo.
