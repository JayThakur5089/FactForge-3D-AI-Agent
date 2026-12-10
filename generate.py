import json,os,subprocess,sys,math,shutil
from pathlib import Path
BASE=Path(__file__).resolve().parent;OUT=BASE/'output';OUT.mkdir(exist_ok=True)
facts=json.loads((BASE/'facts.json').read_text(encoding='utf-8'))
fact=facts[int(os.environ.get('FACT_INDEX','0'))%len(facts)]
script=' '.join([fact['hook']]+fact['lines'])
(OUT/'narration.txt').write_text(script,encoding='utf-8')
(OUT/'metadata.json').write_text(json.dumps({'title':fact['title']+' #Shorts','description':'3D educational animation. Source: '+fact['source']},indent=2))
voice=OUT/'voice.mp3'
subprocess.run([sys.executable,'-m','edge_tts','--voice','en-US-AndrewNeural','--rate=-5%','--text',script,'--write-media',str(voice)],check=True)
if not voice.exists() or voice.stat().st_size<1000:raise RuntimeError('Voice missing')
audio_duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',str(voice)],text=True).strip())
duration=max(15.0,audio_duration+1.0)
subprocess.run(['blender','-b','-t','2','--python',str(BASE/'scene.py'),'--',fact['scene'],str(OUT),str(duration)],check=True)
video=OUT/(fact['id']+'.mp4')
subprocess.run(['ffmpeg','-y','-framerate','12','-start_number','1','-i',str(OUT/'frames'/'frame_%04d.png'),'-i',str(voice),'-filter_complex','[0:v]fps=24,format=yuv420p[v];[1:a]apad=pad_dur=1[a]','-map','[v]','-map','[a]','-t',str(duration),'-c:v','libx264','-preset','veryfast','-crf','19','-c:a','aac','-b:a','192k','-movflags','+faststart',str(video)],check=True)
print('OUTPUT',video,'duration',duration)
