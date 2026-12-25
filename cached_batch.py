"""Batch rendering with verified content-addressed persistent cache."""
import argparse, hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def run(source,out,cache):
 out.mkdir(parents=True,exist_ok=True); cache.mkdir(parents=True,exist_ok=True)
 start=time.perf_counter()
 subprocess.run([sys.executable,str(ROOT/'workflow.py'),str(source),'--out',str(out)],check=True,stdout=subprocess.DEVNULL)
 video_font=Path(os.environ.get('LAB4_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'))
 bold_font=Path(os.environ.get('LAB4_BOLD_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'))
 ffmpeg=subprocess.check_output(['ffmpeg','-version'],text=True).splitlines()[0]
 inputs={'props':digest(out/'props.json'),'render_source':digest(ROOT/'render.py'),'font':digest(video_font),'bold_font':digest(bold_font),'ffmpeg':ffmpeg}
 key=hashlib.sha256(json.dumps(inputs,sort_keys=True).encode()).hexdigest()
 entry=cache/key;meta=entry/'manifest.json';video=entry/'video.mp4'
 hit=False
 if meta.exists() and video.exists():
  info=json.loads(meta.read_text(encoding='utf-8'))
  if info.get('video_sha256')==digest(video):
   shutil.copy2(video,out/'video.mp4');hit=True
 if not hit:
  subprocess.run([sys.executable,str(ROOT/'render.py'),str(out)],check=True,stdout=subprocess.DEVNULL)
  entry.mkdir(exist_ok=True)
  shutil.copy2(out/'video.mp4',video)
  meta.write_text(json.dumps({'inputs':inputs,'video_sha256':digest(video)},ensure_ascii=False,indent=2),encoding='utf-8')
 elapsed=round(time.perf_counter()-start,3)
 return {'input':source.name,'cache_hit':hit,'elapsed_seconds':elapsed,'video_sha256':digest(out/'video.mp4'),'size_bytes':(out/'video.mp4').stat().st_size}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('sources',nargs='+',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--cache',type=Path,required=True);a=p.parse_args()
 results=[]
 for n,source in enumerate(a.sources):results.append(run(source,a.out/f'course_{n+1}',a.cache))
 a.out.mkdir(parents=True,exist_ok=True);(a.out/'batch_report.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(results,ensure_ascii=False,indent=2))
