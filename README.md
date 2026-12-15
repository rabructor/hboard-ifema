# Dashboard de eventos IFEMA MADRID (actualización diaria)

`update_dashboard.py` lee todo el calendario de https://www.ifema.es/calendario/todos, saca el código de
certamen y edición de cada evento (FT27, AR27…), consulta su ficha en `detalleEventoFF.json` y regenera el
dashboard (`index.html`) y los datos (`data.json`). Solo necesita Python 3.8 o superior, sin librerías extra.

```
python update_dashboard.py            # genera ./public/index.html
python update_dashboard.py --out docs # genera ./docs/index.html
```

Si la web de IFEMA no responde o no devuelve eventos, el script se para y **no** sobrescribe el último dashboard.
Si falla la ficha de algún evento, ese evento se muestra con los datos del calendario.

El dashboard muestra arriba la fecha y hora de la última actualización. Si tiene más de 26 horas, aparece el aviso
"⚠ datos de hace N días", que indica que la actualización de las 8:00 no se ha ejecutado.

## Opción A: GitHub Actions + GitHub Pages (recomendada: una URL siempre al día, sin un PC encendido)

1. Sube esta carpeta a un repositorio de GitHub (incluida `.github/workflows/actualizar-dashboard.yml`).
2. En el repositorio, ve a **Settings → Pages → Build and deployment** y elige *Deploy from a branch*,
   rama `main`, carpeta `/docs`.
3. Cada día a las 8:00 (hora de Madrid, con el cambio de hora ya resuelto) el workflow regenera `docs/` y lo publica.
   También puedes lanzarlo a mano desde **Actions → Actualizar dashboard IFEMA → Run workflow**.

Notas: GitHub puede retrasar unos minutos las ejecuciones programadas. En repositorios privados, GitHub Pages
requiere un plan de pago (Team/Enterprise). Si el dashboard está abierto en un navegador, se recarga solo cada hora.

## Opción B: tu PC con Windows

1. Instala Python (https://www.python.org, marca "Add Python to PATH").
2. Haz doble clic en `programar_windows.bat`: crea la tarea "Dashboard IFEMA" a las 8:00 cada día.
3. Abre `public\index.html`. El equipo debe estar encendido a las 8:00 (si no, se ejecuta al lanzar `actualizar.bat`).

## Opción C: Linux / macOS (cron)

```
0 8 * * * cd /ruta/ifema-dashboard && /usr/bin/python3 update_dashboard.py >> actualizar.log 2>&1
```

## Archivos

| Archivo | Para qué sirve |
|---|---|
| `update_dashboard.py` | Extrae los datos y genera el dashboard |
| `template.html` | Diseño del dashboard (HTML + CSS + JS, estilo líquido) |
| `.github/workflows/actualizar-dashboard.yml` | Actualización diaria en GitHub |
| `actualizar.bat`, `programar_windows.bat` | Actualización diaria en Windows |
| `docs/` | Última versión generada (la que publica GitHub Pages) |
