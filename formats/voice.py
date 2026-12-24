"""Lava Story. Run from the repository root. See VOICE.md."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess as sp
import wave

import numpy as np

RATE = 48000


def audio(data, *args):
    cmd = ['ffmpeg', '-v', 'error', *args]
    return sp.check_output(cmd, input=data)


def fx(x, filters):
    raw = audio(x.astype('<f4').tobytes(), '-f', 'f32le', '-ar', str(RATE),
                '-ac', '1', '-i', '-', '-af', filters, '-ar', str(RATE), '-f', 'f32le', '-')
    return np.frombuffer(raw, '<f4').astype(float)


def mix(files, out):
    parts, starts = [], []
    gaps = [.17, .12, .12, .13, .20, .34] if len(files) == 6 else [.13]*(len(files)-1)+[.34]
    for j, path in enumerate(files):
        raw = audio(None, '-i', path, '-ar', str(RATE), '-ac', '1', '-f', 's16le', '-')
        x = np.frombuffer(raw, '<i2') / 32768.
        ix = np.flatnonzero(abs(x) > .005)
        if not ix.size:
            raise SystemExit(f'Тишина в {path}')
        x = x[max(0, ix[0]-1800):ix[-1]+2500]
        if len(x) < 260:
            raise SystemExit(f'Слишком короткий файл {path}')
        x[:110] *= np.linspace(0, 1, 110)
        x[-150:] *= np.linspace(1, 0, 150)
        speed = 1.02 if j == len(files)-1 else 1.055
        y = fx(np.pad(x, (0, 4800)), f'highpass=f=65,atempo={speed}')
        y *= .125 / np.sqrt(np.mean(y*y))
        starts.append(sum(map(len, parts))/RATE)
        parts.extend([y, np.zeros(round(RATE*gaps[j]))])
    v = np.concatenate(parts)
    end = float(np.ceil(len(v)/RATE*30)/30)
    v = np.pad(v, (0, round(RATE*end)-len(v)))
    v = fx(v, 'acompressor=threshold=0.25:ratio=1.6:attack=8:release=110:makeup=1.18,'
              'alimiter=limit=.86:level=0:latency=1')
    with wave.open(str(out/'mix.wav'), 'wb') as w:
        w.setparams((1, 2, RATE, 0, 'NONE', 'NONE'))
        w.writeframes((np.clip(v, -1, 1)*32766).astype('<i2').tobytes())
    (out/'times.json').write_text(json.dumps(dict(starts=starts, end=end)), encoding='utf8')
    print(out/'mix.wav', round(end, 3), 's')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('script', type=Path)
    p.add_argument('out', type=Path)
    p.add_argument('--engine', type=Path, default=Path('C:/TTS'))
    p.add_argument('--ref', type=Path, default=Path('local/Lava-Story'))
    p.add_argument('--seed', type=int, default=167)
    p.add_argument('--temp', type=float, default=.78)
    p.add_argument('--max-new', type=int, default=200)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--take', type=int)
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--mix-only', action='store_true')
    a = p.parse_args()
    script = a.script.read_text(encoding='utf-8-sig').strip()
    if not script or not shutil.which('ffmpeg'):
        p.error('Нужен непустой текст и ffmpeg в PATH')
    lines = re.split(r'\n[ \t\n]*\n', script)
    files = [a.out/f'flow{i}.wav' for i in range(len(lines))]
    if a.take is not None and not 1 <= a.take <= len(lines):
        p.error('Номер дубля от 1 до ' + str(len(lines)))
    exe = a.engine/'build/qwen-tts.exe'
    model = a.engine/'qwen-talker-1.7b-base-Q8_0.gguf'
    codec = a.engine/'codec.gguf'
    wav, txt = a.ref/'story.wav', a.ref/'story.txt'
    for path in files if a.mix_only else [exe, model, codec, wav, txt]:
        if not path.is_file() or not path.stat().st_size:
            p.error(f'Нет файла или он пустой — {path}')
    if a.check:
        print('Файлы найдены. Блоков', len(lines))
        return
    a.out.mkdir(parents=True, exist_ok=True)
    indices = range(len(lines)) if a.take is None else [a.take-1]
    targets = [] if a.mix_only else [files[i] for i in indices]
    if a.take is None:
        targets.extend([a.out/'mix.wav', a.out/'times.json'])
    for path in targets:
        if path.exists():
            p.error(f'Уже существует {path}. Выбери новую папку или сохрани старую версию отдельно.')
    if not a.mix_only:
        for i in indices:
            sp.run([exe, '--model', model, '--codec', codec, '--lang', 'Russian',
                    '--device', 'CPU', '--ref-wav', wav, '--ref-text', txt,
                    '--seed', str(a.seed+i), '--temp', str(a.temp),
                    '--max-new', str(a.max_new), '-o', files[i]],
                   input=lines[i].encode('utf8'), check=True)
    if a.take is None:
        mix(files, a.out)


if __name__ == '__main__':
    main()
