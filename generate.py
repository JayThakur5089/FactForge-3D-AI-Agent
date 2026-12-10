import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / 'output'
OUT.mkdir(exist_ok=True)

facts = json.loads((BASE / 'facts.json').read_text(encoding='utf-8'))
fact = facts[int(os.environ.get('FACT_INDEX', '0')) % len(facts)]
script = ' '.join([fact['hook']] + fact['lines'])
(OUT / 'narration.txt').write_text(script, encoding='utf-8')
(OUT / 'metadata.json').write_text(json.dumps({
    'title': fact['title'] + ' #Shorts',
    'description': '3D educational animation. Source: ' + fact['source']
}, indent=2), encoding='utf-8')

voice = OUT / 'voice.mp3'
subprocess.run([
    sys.executable, '-m', 'edge_tts', '--voice', 'en-US-AndrewNeural',
    '--rate=-5%', '--text', script, '--write-media', str(voice)
], check=True)
if not voice.exists() or voice.stat().st_size < 1000:
    raise RuntimeError('Narration file missing or empty')

def probe_duration(path):
    return float(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_entries', 'format=duration',
        '-of', 'default=noprint_wrappers=1:nokey=1', str(path)
    ], text=True).strip())

audio_duration = probe_duration(voice)
duration = max(15.0, audio_duration + 1.0)

# Estimated 2-4 word caption groups. Word timing is proportional, not forced alignment.
words = re.findall(r"\S+", script)
groups = []
i = 0
while i < len(words):
    n = min(3, len(words) - i)
    groups.append(' '.join(words[i:i+n]))
    i += n
weights = [max(1, sum(len(w.strip('.,!?')) for w in group.split())) for group in groups]
total = sum(weights)

def timestamp(t):
    h = int(t // 3600)
    m = int(t // 60) % 60
    s = int(t) % 60
    cs = int(round((t - int(t)) * 100))
    if cs == 100:
        s += 1
        cs = 0
    return f'{h}:{m:02d}:{s:02d}.{cs:02d}'

def ass_escape(text):
    return text.replace('\\', '').replace('{', '(').replace('}', ')')

ass = OUT / 'captions.ass'
header = '''[Script Info]
ScriptType: v4.00+
PlayResX: 540
PlayResY: 960
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Pop,DejaVu Sans,44,&H0000F8FF,&H0000F8FF,&H00100B0B,&H78000000,-1,0,0,0,100,100,0,0,1,4,2,2,32,32,170,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
lines = [header]
position = 0
for group, weight in zip(groups, weights):
    start = audio_duration * position / total
    position += weight
    end = audio_duration * position / total
    # Subtle size pop and fade-in, placed above Shorts controls.
    text = r'{\fad(90,100)\fscx88\fscy88\t(0,150,\fscx100\fscy100)}' + ass_escape(group.upper())
    lines.append(f'Dialogue: 0,{timestamp(start)},{timestamp(end)},Pop,,0,0,0,,{text}\n')
ass.write_text(''.join(lines), encoding='utf-8')

# Blender renders one continuous animation matching narration length.
subprocess.run([
    'blender', '-b', '-t', '2', '--python', str(BASE / 'scene.py'),
    '--', fact['scene'], str(OUT), str(duration)
], check=True)

frames = OUT / 'frames' / 'frame_%04d.png'
video = OUT / (fact['id'] + '.mp4')
# ASS captions are burned in. No shell interpolation; filenames are relative to output.
subprocess.run([
    'ffmpeg', '-y', '-framerate', '12', '-start_number', '1', '-i', str(frames),
    '-i', str(voice),
    '-filter_complex',
    '[0:v]fps=24,subtitles=filename=output/captions.ass,format=yuv420p[v];[1:a]apad=pad_dur=1[a]',
    '-map', '[v]', '-map', '[a]', '-t', str(duration),
    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19',
    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(video)
], cwd=BASE, check=True)
print('Created:', video)
print('Duration:', duration)
print('Caption timing is estimated; review synchronization before publishing.')
