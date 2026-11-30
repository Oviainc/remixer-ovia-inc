#!/usr/bin/env python3
"""Remixer engine: neural remix from up to 3 reference songs + a prompt.

Route: Meta MusicGen (audiocraft).
- Preferred model: facebook/musicgen-melody. The reference songs are
  combined into one melody reference (the strongest 30 s of each, in
  order) and the model generates a totally new track conditioned on
  that melody plus the text prompt.
- Fallback model: facebook/musicgen-small with audio continuation from
  the reference, used automatically if the melody model cannot load
  (for example on a low-memory machine).

No audio is copied: conditioning steers generation, the output is a
new performance rendered by the model. Output: WAV + MP3.
"""
import os, sys, json, subprocess, argparse

MODEL_MELODY = "facebook/musicgen-melody"
MODEL_SMALL = "facebook/musicgen-small"


def _load_audio(path, sr_target=32000):
    # Decode with soundfile: the torchaudio build paired with recent torch
    # routes torchaudio.load through torchcodec, which may not be installed.
    import torch, soundfile as sf
    import torchaudio
    data, sr = sf.read(path, always_2d=True, dtype="float32")
    wav = torch.from_numpy(data.T)
    if wav.shape[0] > 1:
        wav = wav.mean(dim=0, keepdim=True)
    if sr != sr_target:
        wav = torchaudio.functional.resample(wav, sr, sr_target)
    return wav


def _strongest_window(wav, seconds=30, sr=32000):
    """Return the loudest `seconds`-long window of a mono waveform."""
    import torch
    n = int(seconds * sr)
    if wav.shape[-1] <= n:
        return wav
    energy = wav[0].pow(2)
    kernel = torch.ones(1, 1, sr) / sr
    smooth = torch.nn.functional.conv1d(energy.view(1, 1, -1), kernel).view(-1)
    step = max(1, (wav.shape[-1] - n) // 200)
    best, best_e = 0, -1.0
    for start in range(0, wav.shape[-1] - n, step):
        e = float(smooth[start // sr] if start // sr < len(smooth) else 0)
        if e > best_e:
            best_e, best = e, start
    return wav[:, best:best + n]


def build_reference(paths, workdir):
    """Combine up to 3 songs into one melody reference WAV."""
    import torch, soundfile as sf
    parts = []
    for p in paths[:3]:
        wav = _load_audio(p)
        parts.append(_strongest_window(wav))
    ref = torch.cat(parts, dim=-1)
    out = os.path.join(workdir, "reference.wav")
    sf.write(out, ref.numpy().T, 32000)
    return out, ref


def remix(paths, prompt, duration=30, out_base="output/remix", seed=None):
    import torch
    from audiocraft.models import MusicGen
    from audiocraft.data.audio import audio_write

    workdir = os.path.dirname(os.path.abspath(out_base)) or "."
    os.makedirs(workdir, exist_ok=True)
    ref_path, ref_wav = build_reference(paths, workdir)

    used = MODEL_MELODY
    if os.environ.get("REMIXER_MODEL", "").strip().lower() == "small":
        used = MODEL_SMALL
        model = MusicGen.get_pretrained(MODEL_SMALL)
    else:
        try:
            model = MusicGen.get_pretrained(MODEL_MELODY)
        except Exception as e:
            print(f"[engine] melody model unavailable ({e}); falling back to small", file=sys.stderr)
            used = MODEL_SMALL
            model = MusicGen.get_pretrained(MODEL_SMALL)
    model.set_generation_params(duration=duration, top_k=250, top_p=0.0,
                                temperature=1.0, cfg_coef=3.0)
    if seed is not None:
        torch.manual_seed(seed)

    if used == MODEL_MELODY:
        wav = model.generate_with_chroma([prompt], [ref_wav], progress=False)
    else:
        sr = model.sample_rate
        # Continuation prompt must be shorter than the total duration:
        # the model asserts start_offset < max_gen_len, so cap at 10 s.
        prompt_wav = ref_wav[:, :int(10 * 32000)]
        if prompt_wav.shape[-1] < int(10 * 32000):
            prompt_wav = torch.nn.functional.pad(prompt_wav, (0, int(10 * 32000) - prompt_wav.shape[-1]))
        wav = model.generate_continuation(prompt_wav, 32000, [prompt], progress=False)

    audio_write(out_base, wav[0].cpu(), model.sample_rate, strategy="loudness", loudness_compressor=True)
    wav_out = out_base + ".wav"
    mp3_out = out_base + ".mp3"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav_out,
                    "-codec:a", "libmp3lame", "-b:a", "192k", mp3_out], check=True)
    info = {"model": used, "prompt": prompt, "duration_sec": duration,
            "references": [os.path.basename(p) for p in paths[:3]],
            "wav": wav_out, "mp3": mp3_out}
    with open(out_base + ".json", "w") as f:
        json.dump(info, f, indent=2)
    return info


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("songs", nargs="+", help="up to 3 reference songs")
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--duration", type=int, default=30)
    ap.add_argument("--out", default="output/remix")
    ap.add_argument("--seed", type=int, default=None)
    a = ap.parse_args()
    print(json.dumps(remix(a.songs, a.prompt, a.duration, a.out, a.seed), indent=2))
