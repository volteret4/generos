# generos

Flask (`app.py`) + web estática (`static/`). SQLite en `GENEROS_DB` (esquema en `db.py`, se crea solo).

- `biblioteca.py`: raíces (`GENEROS_ROOTS`), escaneo incremental y lectura/escritura de GENRE con mutagen. Solo se escribe GENRE.
- `fuentes.py`: propuestas (fichero, carpeta, escuchowsky, Last.fm, Discogs, MusicBrainz) con caché de 30 días.
- `juego.py`: modo «Jugar» y AudioMuse opcional.
- Una raíz en `GENEROS_DIFERIDAS` nunca se escribe aquí: va a `mix_pending` (`/api/mix/pendientes`, `/api/mix/hecho`).
- Nada de rutas ni nombres de bibliotecas concretas en el código: todo por entorno (`.env.example`).
- `tools/escanear.py [URL] [--raiz R]`: lanza `/api/escanear`, sondea `/api/stats` hasta que acaba e imprime una línea limpia; código 1 si el escaneo falla, 2 si no responde. Es lo que usar desde cron/tg_run: la respuesta de `/api/escanear` trae `"error":""` (tg_run la tomaba por error) y no dice cómo acabó el escaneo.
