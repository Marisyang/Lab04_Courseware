"""Render the same JSON storyboard to H.264, 1280×720/30fps, without network."""
from pathlib import Path
import json, sys, subprocess, time, os, uuid
from PIL import Image,ImageDraw,ImageFont
W,H=1280,720
BG='#e7e5da'; INK='#173c39'; MUT='#526965'; PAPER='#fffdf4'; ACC='#147d6c'; GOLD='#d59c59'
FONT=os.environ.get('LAB4_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
BOLD=os.environ.get('LAB4_BOLD_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
def font(size,bold=False):return ImageFont.truetype(BOLD if bold else FONT,size,index=2 if str(FONT).endswith('.ttc') and 'NotoSansCJK' in FONT else 0)
def draw_text(d,x,y,s,size=30,color=INK,bold=False,width=1000):
    f=font(size,bold); lines=[]
    for part in s.splitlines():
        line=''
        for ch in part:
            if d.textlength(line+ch,font=f)>width and line:lines.append(line);line=ch
            else:line+=ch
        lines.append(line)
    for line in lines:d.text((x,y),line,font=f,fill=color);y+=int(size*1.48)
    return y
def rect(d,xy,fill=PAPER,r=16):d.rounded_rectangle(xy,radius=r,fill=fill)
def arrow(d,x,y,x2,y2,color=ACC):
    d.line((x,y,x2,y2),fill=color,width=5)
    if x2>x:d.polygon([(x2,y2),(x2-16,y2-10),(x2-16,y2+10)],fill=color)
    elif x2<x:d.polygon([(x2,y2),(x2+16,y2-10),(x2+16,y2+10)],fill=color)
    elif y2>y:d.polygon([(x2,y2),(x2-10,y2-16),(x2+10,y2-16)],fill=color)
    else:d.polygon([(x2,y2),(x2-10,y2+16),(x2+10,y2+16)],fill=color)
def diagram(d,p):
    x=875;y=220;title=p['title'];rect(d,(835,175,1218,610),'#d4dfd3')
    if title.startswith('栈：') or title.startswith('顺序栈'):
        for i in range(3):
            rect(d,(930,430-i*65,1100,485-i*65),ACC if i==2 else PAPER,8)
            draw_text(d,1000,435-i*65,str(i+1),27,PAPER if i==2 else INK,True)
        arrow(d,1015,210,1015,283);draw_text(d,865,510,'顶部进出',26,INK,True)
    elif title.startswith('队列'):
        for i in range(3):
            rect(d,(875+i*100,340,960+i*100,425),PAPER,9);draw_text(d,901+i*100,360,str(i+1),34,INK,True)
        arrow(d,1184,455,876,455);draw_text(d,870,290,'出队 ←  进入',25,INK,True)
    elif title.startswith('循环队列'):
        for i,(xx,yy) in enumerate([(965,245),(1090,345),(965,445),(840+10,345)]):
            rect(d,(xx,yy,xx+92,yy+70),ACC if i==0 else PAPER,10);draw_text(d,xx+29,yy+14,str(i),28,PAPER if i==0 else INK,True)
        arrow(d,910,338,960,290);draw_text(d,885,535,'(3 + 1) mod 4 = 0',24)
    else:
        draw_text(d,865,240,'学习目标',26,ACC,True,320)
        draw_text(d,865,290,p['objective'],30,INK,True,320)
        draw_text(d,865,410,p['example'],22,MUT,False,320)
def frame(props,s,idx,phase=''):
    im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im);d.rectangle((0,0,W,83),fill=INK)
    draw_text(d,50,22,'知识航站 / '+props['title'],26,PAPER,True,1080)
    draw_text(d,1120,26,f'{idx+1:02d}/{len(props["storyboard"]):02d}',20,PAPER)
    kind=s['kind']; p=next((p for p in props['points'] if p['id']==s['point_id']),None)
    if kind=='intro':
        draw_text(d,65,150,'从概念到练习',27,ACC,True);draw_text(d,65,205,props['title'],65,INK,True)
        draw_text(d,65,320,'学习路线',27,MUT,True)
        for i,pt in enumerate(props['points']):
            xx=65+(i%2)*576;yy=378+(i//2)*104
            rect(d,(xx,yy,xx+550,yy+84));draw_text(d,xx+22,yy+22,f'{i+1:02d}  {pt["title"]}',27,INK,True,505)
    elif kind=='concept':
        draw_text(d,65,108,'概念讲解',22,ACC,True);draw_text(d,65,144,p['title'],43,INK,True)
        rect(d,(65,215,805,610))
        y=draw_text(d,90,240,p['summary'],32,INK,False,680)+12
        y=draw_text(d,90,y,'易错：'+p['pitfall'],26,'#91512e',True,680)+12
        if len(s['text'].splitlines())>2:
            y=draw_text(d,90,y,'目标：'+p['objective'],24,ACC,True,680)+6
            if p['example']:draw_text(d,90,y,'例如：'+p['example'],23,MUT,False,680)
        diagram(d,p)
    elif kind=='quiz':
        q=p['quiz'];draw_text(d,65,108,'随堂测验 / '+p['title'],23,ACC,True)
        y=draw_text(d,65,150,q['question'],39,INK,True,1135)
        for i,o in enumerate(q['options']):
            xx=65+(i%2)*580;yy=270+(i//2)*100
            rect(d,(xx,yy,xx+550,yy+82), '#b8e2cc' if phase=='answer' and i==q['answer'] else PAPER)
            draw_text(d,xx+22,yy+21,chr(65+i)+'. '+o,28,INK,True,505)
        if phase=='answer':draw_text(d,65,500,'答案 '+chr(65+q['answer'])+'  |  '+q['explanation'],28,ACC,True,1150)
        else:draw_text(d,65,515,'先想一想，再看答案。',27,MUT)
    else:
        draw_text(d,65,145,'本节回顾',58,INK,True)
        for i,pt in enumerate(props['points']):
            draw_text(d,90,255+i*78,f'{i+1:02d}  {pt["title"]}  /  {pt["objective"]}',31,INK,True,1130)
        draw_text(d,65,595,'下一步：打开离线学习游戏，检查掌握情况。',27,ACC,True)
    d.rectangle((60,665,1220,674),fill='#c7cfc2');d.rectangle((60,665,60+int(1160*(idx+1)/len(props['storyboard'])),674),fill=ACC)
    return im
def render(out):
    props=json.loads((out/'props.json').read_text()); stills=out/'stills';stills.mkdir(exist_ok=True)
    start=time.perf_counter();job=uuid.uuid4().hex[:10];frames=[];log=[]
    for i,s in enumerate(props['storyboard']):
        phases=[('',s['seconds'])]
        if s['kind']=='quiz':phases=[('question',s['seconds']-4),('answer',4)]
        for phase,secs in phases:
            name=f'{i:02d}_{s["kind"]}'+('_'+phase if phase else '')+'.png'
            if secs<=0:continue
            path=stills/name;frame(props,s,i,phase).save(path);frames.append((path.resolve(),secs))
        log.append(f'{job} prepared {i+1}/{len(props["storyboard"])} scenes')
    listing=out/'concat.txt';listing.write_text(''.join(f"file '{path}'\nduration {secs}\n" for path,secs in frames)+f"file '{frames[-1][0]}'\n")
    output=out/'video.mp4'
    cmd=['ffmpeg','-y','-hide_banner','-loglevel','error','-f','concat','-safe','0','-i',str(listing),'-vf','fps=30','-t',str(props['frames']/30),'-c:v','libx264','-preset','ultrafast','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart','-progress','pipe:1',str(output)]
    proc=subprocess.run(cmd,check=True,capture_output=True,text=True)
    log.extend(proc.stdout.splitlines());seconds=round(time.perf_counter()-start,3)
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames,width,height,r_frame_rate:format=duration,size','-of','json',str(output)]))
    record=dict(job_id=job,elapsed_seconds=seconds,size_bytes=output.stat().st_size,probe=probe,status='done')
    (out/'render.json').write_text(json.dumps(record,indent=2));(out/'render.log').write_text('\n'.join(log)+f'\n{job} DONE {seconds}s {record["size_bytes"]} bytes\n')
    listing.unlink();print(record)
if __name__=='__main__':render(Path(sys.argv[1]))
