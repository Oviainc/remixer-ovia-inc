# Remixer — OVIA Inc

**Sube hasta 3 canciones, escribe la dirección y recibe una versión totalmente nueva.**

Remixer es una pequeña aplicación web con un motor neuronal. La página recibe
hasta tres canciones de referencia (archivos de audio) y una dirección en
texto. El motor construye una melodía de referencia con los pasajes más
fuertes de las canciones subidas y genera una pista completamente nueva con
el modelo MusicGen Melody de Meta, guiado por esa melodía y por la dirección.
No se copia ni se samplea nada: el resultado es una nueva interpretación,
entregada como MP3 descargable.

Edición en inglés: [README.md](README.md) · Edición en francés: [README.fr.md](README.fr.md)

## Cómo funciona

1. **Referencia**: cada canción subida se analiza y se conservan sus 30
   segundos más fuertes. Hasta tres canciones se unen, en orden, en una sola
   melodía de referencia.
2. **Generación**: `facebook/musicgen-melody` crea una pista nueva a partir
   de la dirección, siguiendo la melodía de referencia. Si ese modelo no
   puede cargarse en la máquina (poca memoria), el motor pasa a
   `facebook/musicgen-small` en modo de continuación de audio desde la
   referencia.
3. **Entrega**: la página reproduce el resultado en el navegador y ofrece el
   MP3 para descargar.

## Ejecución

```bash
pip install -r requirements.txt   # torch (CPU) + audiocraft
python3 server.py                 # página + motor en http://127.0.0.1:8765
```

Abre la página, añade de 1 a 3 canciones, escribe una dirección y pulsa el
botón. El render se hace localmente en la máquina que ejecuta el servidor;
en una máquina sin tarjeta gráfica, un render de 30 segundos tarda un rato.
Un render a la vez.

Por línea de comandos, sin la página:

```bash
python3 engine.py cancion1.mp3 cancion2.mp3 --prompt "techno duro con rebote, más brillante y más duro" --duration 30 --out output/remix
```

## Archivos

- `index.html` — la página (selector de inglés, francés y español integrado)
- `server.py` — sirve la página y ejecuta los renders (`POST /remix`)
- `engine.py` — el motor de remix neuronal (MusicGen Melody, respaldo small)
- `requirements.txt` — dependencias de Python

- **Las direcciones se aceptan tal como se escriben.** Los nombres de artistas, las referencias de estilo y cualquier otra dirección pasan al modelo tal cual; la aplicación no bloquea ni reescribe direcciones.
## Límites honestos

- La calidad viene del modelo, y el modelo de melodía es la ruta más fuerte
  que corre en una máquina modesta. Una máquina con tarjeta gráfica renderiza
  más rápido y puede correr los modelos más grandes.
- Los renders son cortos (hasta 30 s por pasada en esta configuración). Las
  piezas más largas se construyen encadenando pasadas.
- Los pesos de los modelos son de Meta, bajo su propia licencia
  (CC BY-NC 4.0 para los pesos de MusicGen); este código es MIT. No vendas
  salidas hechas con los pesos originales sin revisar esa licencia.

## Licencia

MIT para el código de este repositorio. Los pesos de los modelos no están
incluidos y conservan sus propios términos.
