import json, os, subprocess, shutil, sys
from pathlib import Path
BASE=Path(__file__).resolve().parent
OUT=BASE/'output'; OUT.mkdir(exist_ok=True)
facts=json.loads((BASE/'facts.json').read_text())
index=int(os.environ.get('FACT_INDEX','0'))%len(facts)
fact=facts[index]
(OUT/'metadata.json').write_text(json.dumps({'title':fact['title']+' #Shorts','description':'Original 3D educational animation. Learn more: '+fact['source'],'fact_id':fact['id']},indent=2))
script=' '.join([fact['hook']]+fact['lines'])
(OUT/'narration.txt').write_text(script)
if not shutil.which('blender'): sys.exit('Blender missing. Install Blender before running.')
subprocess.run(['blender','-b','-t','2','--python',str(BASE/'scene.py'),'--',fact['scene'],str(OUT)],check=True)
if not shutil.which('ffmpeg'): sys.exit('FFmpeg missing.')
# Narration uses locally installed espeak-ng (free, but robotic). Replace WAV with a better licensed voice later.
wav=OUT/'voice.wav'
if shutil.which('espeak-ng'):
    subprocess.run(['espeak-ng','-v','en-us','-s','145','-w',str(wav),script],check=True)
else:
    print('espeak-ng unavailable: producing silent preview. Install it for narration.')
frames=OUT/'frames'/'frame_%04d.png'
cmd=['ffmpeg','-y','-framerate','24','-i',str(frames)]
if wav.exists(): cmd+=['-i',str(wav),'-filter_complex','[1:a]apad[a]','-map','0:v','-map','[a]','-shortest']
cmd+=['-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-crf','22']
if wav.exists():cmd+=['-c:a','aac','-b:a','128k']
cmd+=['-movflags','+faststart',str(OUT/(fact['id']+'.mp4'))]
subprocess.run(cmd,check=True)
print('Done:',OUT/(fact['id']+'.mp4'))
