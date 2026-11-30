# Remixer — OVIA Inc

**Drop up to 3 songs, write the direction, get a totally new version back.**

Remixer is a small web app plus a neural engine. The page takes up to three
reference songs (audio uploads) and a text prompt. The engine builds a melody
reference from the strongest passages of the uploads and generates a brand
new track with Meta's MusicGen melody model, conditioned on that melody and
on the prompt. Nothing is sampled or copied: the output is a new performance,
returned as a downloadable MP3.

French edition: [README.fr.md](README.fr.md) · Spanish edition: [README.es.md](README.es.md)

## How it works

1. **Reference**: each uploaded song is scanned and its strongest 30 seconds
   are kept. Up to three songs are joined, in order, into one melody
   reference.
2. **Generation**: `facebook/musicgen-melody` renders a new track from the
   prompt, following the reference melody. If that model cannot load on the
   machine (low memory), the engine falls back to `facebook/musicgen-small`
   in audio-continuation mode from the reference.
3. **Delivery**: the page plays the result in the browser and offers the MP3
   for download.

## Run it

```bash
pip install -r requirements.txt   # torch (CPU) + audiocraft
python3 server.py                 # page + engine on http://127.0.0.1:8765
```

Open the page, add 1 to 3 songs, write a prompt, press the button. Rendering
is done locally on the machine running the server; on a CPU-only machine a
30 second render takes a while. One render runs at a time.

Command line, without the page:

```bash
python3 engine.py song1.mp3 song2.mp3 --prompt "hard techno with bounce, brighter and harder" --duration 30 --out output/remix
```

## Files

- `index.html` — the page (English, French, Spanish picker built in)
- `server.py` — serves the page and runs renders (`POST /remix`)
- `engine.py` — the neural remix engine (MusicGen melody, small fallback)
- `requirements.txt` — Python dependencies

- **Prompts are accepted as written.** Artist names, style references and any other direction in the prompt go to the model as-is; the app does not block or rewrite prompts.
## Honest limits

- Quality comes from the model, and the melody model is the strongest route
  that runs on a modest machine. A GPU machine renders faster and can run
  the larger models.
- Renders are short (up to 30 s per pass on this setup). Longer pieces are
  built by chaining passes.
- Model weights are Meta's, under their own licence (CC BY-NC 4.0 for the
  MusicGen weights); this code is MIT. Do not sell output made with the
  stock weights without checking that licence.

## Licence

MIT for the code in this repository. Model weights are not included and keep
their own terms.
