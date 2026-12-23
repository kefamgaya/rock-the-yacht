#!/usr/bin/env python3
"""Print candidate accents and a pulse estimate for one owner-supplied excerpt."""
import argparse
from fractions import Fraction
import json
import math
from pathlib import Path
import subprocess
import numpy as np

SR, HOP, WINDOW = 16000, 80, 1024
HZ = SR // HOP


def measure(samples):
    padded = np.pad(samples, WINDOW // 2)
    windows = np.lib.stride_tricks.sliding_window_view(padded, WINDOW)[::HOP]
    spectra = np.abs(np.fft.rfft(windows * np.hanning(WINDOW), axis=1))
    logs = np.log1p(2 * spectra)
    # Four hops separate the windows. Timestamp the centre of each comparison.
    flux = np.maximum(logs[4:] - logs[:-4], 0)
    rise = flux.mean(axis=1)
    centred = rise - rise.mean()
    energy = float(centred @ centred)
    if energy < 1e-7:
        return [], None
    corr = np.correlate(centred, centred, 'full')[len(centred)-1:] / energy
    def peaks(x):
        return np.flatnonzero((x[1:-1] >= x[:-2]) & (x[1:-1] > x[2:])) + 1
    # A syncopated rhythm may have its strongest correlation at a dotted beat.
    # Score one through four beats and include a separate measure of bass attacks.
    bass = flux[:, 1:10].mean(axis=1)
    bass -= bass.mean()
    bass_energy = float(bass @ bass)
    if bass_energy > 1e-7:
        bass_corr = np.correlate(bass, bass, 'full')[len(bass)-1:] / bass_energy
        corr = .65*corr + .35*bass_corr
    bpm = None
    periods = np.arange(60*HZ/185, min(60*HZ/65, len(rise)/5), .05)
    if len(periods):
        scores = sum(np.interp(periods*n, np.arange(len(corr)), corr)
                     for n in range(1, 5)) / 4
        best = int(np.argmax(scores))
        if scores[best] >= .18:
            bpm = round(float(60*HZ/periods[best]), 1)
    baseline = np.median(rise)
    cutoff = baseline + .15*(np.percentile(rise, 99)-baseline)
    accepted = []
    for i in sorted(peaks(rise), key=lambda i: -rise[i]):
        if rise[i] <= cutoff:
            break
        if all(abs(i-other) >= .1*HZ for other in accepted):
            accepted.append(int(i))
    return [((i+2)/HZ, round(float(rise[i]/rise.max()), 3))
            for i in sorted(accepted)], bpm


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('file', type=Path)
    p.add_argument('--start', type=float, default=0, help='source seconds')
    p.add_argument('--seconds', type=float, default=30, help='maximum excerpt length in seconds')
    p.add_argument('--fps', type=Fraction, required=True, help='timeline fps, e.g. 30000/1001')
    a = p.parse_args()
    if not a.file.is_file() or not math.isfinite(a.start) or a.start < 0 or not 0 < a.seconds <= 30 or a.fps <= 0:
        p.error('Provide a local file, nonnegative start, positive fps and up to 30 seconds.')
    try:
        raw = subprocess.check_output([
            'ffmpeg', '-nostdin', '-v', 'error', '-ss', str(a.start), '-i', str(a.file.resolve()),
            '-t', str(a.seconds), '-map', '0:a:0', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'
        ])
    except (OSError, subprocess.CalledProcessError) as exc:
        p.error(f'Cannot read audio with FFmpeg. {exc}')
    samples = np.frombuffer(raw, dtype='<f4')
    if len(samples) < SR/4 or not np.isfinite(samples).all():
        p.error('Need at least 0.25 seconds of usable audio.')
    accents, bpm = measure(samples)
    duration = len(samples) / SR
    fps = float(a.fps)
    hits = []
    for t, strength in accents:
        frame = round(t*fps)
        if frame/fps < duration:
            hits.append(dict(source_s=round(a.start+t, 6), reel_s=round(t, 6),
                             frame=frame, relative_strength=strength))
    print(json.dumps(dict(source=a.file.name, start_s=a.start, seconds=round(duration, 6),
                          fps=str(a.fps), candidate_bpm=bpm, candidate_accents=hits), indent=2))


if __name__ == '__main__':
    main()
