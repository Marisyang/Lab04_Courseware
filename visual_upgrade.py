"""Create a reproducible A/B visual upgrade of the first concept from workflow props."""
import sys,json,subprocess,time
from pathlib import Path
from PIL import ImageDraw
import render as base_render
from render import frame,draw_text,rect,arrow,INK,PAPER,ACC,MUT
_orig_draw=base_render.draw_text
def tighter(d,x,y,s,size=30,color=INK,bold=False,width=1000):
    if x==90 and size==32: size=29
    return _orig_draw(d,x,y,s,size,color,bold,width)
base_render.draw_text=tighter
root=Path(__file__).resolve().parent
out=Path(sys.argv[1] if len(sys.argv)>1 else root/'output/visual_upgrade');out.mkdir(parents=True,exist_ok=True)
props=json.loads((root/'output/stack/props.json').read_text(encoding='utf-8'))
intro=props['storyboard'][0]; concept=props['storyboard'][1]; p=props['points'][0]
fps=8; duration=intro['seconds']+concept['seconds']
command=['ffmpeg','-y','-v','error','-f','rawvideo','-pixel_format','rgb24','-video_size','1280x720','-framerate',str(fps),'-i','pipe:0','-vf','fps=30','-t',str(duration),'-c:v','libx264','-preset','ultrafast','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'video_visual_upgrade.mp4')]
t=time.perf_counter();proc=subprocess.Popen(command,stdin=subprocess.PIPE)
for n in range(duration*fps):
 second=n/fps
 if second<intro['seconds']:
  im=frame(props,intro,0);d=ImageDraw.Draw(im)
  pct=min(1,(second+.25)/intro['seconds']);d.rounded_rectangle((65,620,65+int(555*pct),629),radius=4,fill=ACC)
 else:
  im=frame(props,concept,1);d=ImageDraw.Draw(im)
  rect(d,(835,175,1218,610),'#d4dfd3')
  t0=second-intro['seconds'];stage=int(t0//3)%7
  # 1, 2, 3 入栈后，再按 3, 2, 1 出栈；each stage has a visible label.
  counts=[0,1,2,3,2,1,0];cnt=counts[stage]
  draw_text(d,865,204,['空栈','1 入栈','2 入栈','3 入栈','3 出栈','2 出栈','1 出栈'][stage],28,INK,True,300)
  for i in range(cnt):
   rect(d,(930,470-i*65,1100,525-i*65),ACC if i==cnt-1 else PAPER,8)
   draw_text(d,997,478-i*65,str(i+1),27,PAPER if i==cnt-1 else INK,True)
  draw_text(d,862,560,'只在栈顶进出',24,INK,True,320)
 if n in [0,intro['seconds']*fps, (intro['seconds']+9)*fps]:
  im.save(out/('frame_%03d.png'%n))
 proc.stdin.write(im.tobytes())
proc.stdin.close()
if proc.wait()!=0:raise RuntimeError('ffmpeg failed')
elapsed=round(time.perf_counter()-t,3)
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=nb_read_frames,width,height:format=duration,size','-of','json',str(out/'video_visual_upgrade.mp4')]))
subprocess.run(['ffmpeg','-y','-v','error','-ss','0','-i',str(root/'output/stack/video.mp4'),'-t',str(duration),'-an','-c:v','libx264','-preset','ultrafast','-crf','21','-pix_fmt','yuv420p',str(out/'video_visual_reference.mp4')],check=True)
report={'source':'output/stack/props.json','method':'Pillow parameterized animation + FFmpeg','fps_input':fps,'fps_output':30,'scenes':['intro progress','stack push/pop diagram'],'duration':duration,'render_seconds':elapsed,'size_bytes':(out/'video_visual_upgrade.mp4').stat().st_size,'reference_size_bytes':(out/'video_visual_reference.mp4').stat().st_size,'probe':probe,'offline':True,'narration':'none','blind_review':'pending'}
(out/'visual_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
