import argparse, json, math, re, time, hashlib, subprocess, sys
from pathlib import Path
from collections import Counter
FPS=30
def parse(paths):
    points=[]; titles=[]
    for path in paths:
        txt=Path(path).read_text(encoding='utf-8-sig')
        title=re.search(r'^#\s+(.+)$',txt,re.M)
        if not title: raise ValueError(f'{path}: missing title')
        titles.append(title[1])
        for block in re.split(r'^##\s+',txt,flags=re.M)[1:]:
            name,*lines=block.splitlines()
            fields={}
            for line in lines:
                m=re.match(r'^\s*[-*]\s*(要点|易错|目标|例子|练习)\s*[:：]\s*(.*)',line)
                if m: fields[m[1]]=m[2].strip()
            parts=[x.strip() for x in re.split(r'[|｜]',fields.get('练习',''))]
            quiz={'question':parts[0],'options':[],'answer':-1,'explanation':''}
            for item in parts[1:]:
                m=re.match(r'^([A-D])[.、．)）]\s*(.+)',item,re.I)
                if m: quiz['options'].append(m[2]); continue
                m=re.match(r'^答案[:：]\s*([A-D])\s*$',item,re.I)
                if m: quiz['answer']=ord(m[1].upper())-65;continue
                m=re.match(r'^解析[:：]\s*(.*)',item)
                if m: quiz['explanation']=m[1]
            key=name.strip()
            points.append(dict(id=f'p{len(points)+1}',title=key,summary=fields.get('要点',''),pitfall=fields.get('易错',''),objective=fields.get('目标','解释'+key),example=fields.get('例子',''),quiz=quiz,source=Path(path).name))
    if not points: raise ValueError('未解析出知识点')
    return ' / '.join(titles),points
def count(s):return len(re.sub(r'\s','',s))
def valid(q):return bool(q['question'] and len(q['options'])==4 and all(q['options']) and 0<=q['answer']<4 and q['explanation'])
def scene(kind,p=None,sec=0,text=''):
    return dict(kind=kind,point_id=p['id'] if p else None,title=p['title'] if p else '',text=text,seconds=sec,frames=int(sec*FPS),chars=count(text),cps=round(count(text)/sec,2) if sec else 0,intent={'intro':'引入目标','concept':'解释与辨析','quiz':'练习与反馈','outro':'回顾'}[kind])
def storyboard(points,adaptive=False):
    ss=[scene('intro',sec=4)]
    for p in points:
        # No deletion or hallucination: the note, pitfall and teaching fields are all verbatim.
        content=p['summary']+'\n'+p['pitfall']
        if adaptive: content+='\n'+p['objective']+ ('\n'+p['example'] if p['example'] else '')
        ss.append(scene('concept',p,max(7,math.ceil(count(content)/5)) if adaptive else 7,content))
        ss.append(scene('quiz',p,max(10,math.ceil(count(p['quiz']['question']+' '.join(p['quiz']['options'])+p['quiz']['explanation'])/5)+3) if adaptive else 10,p['quiz']['question']))
    ss.append(scene('outro',sec=5));return ss
def gate(points,ss,game,budget,enhanced=True,minimum=3):
    res=[]
    def check(id,ok,hint='',warn=False):res.append(dict(id=id,status='pass' if ok else ('warn' if warn else 'fail'),hint='' if ok else hint))
    check('coverage',len(points)>=minimum,'增加知识点')
    check('fidelity',all(p['summary'] and p['pitfall'] for p in points),'补全原文')
    check('reading_speed',all(s['cps']<=5 for s in ss if s['kind']=='concept'),'延长讲解时间，保留全文',True)
    check('quiz_validity',sum(valid(p['quiz']) for p in points)/len(points)>=.8,'检查练习')
    check('duration_budget',sum(s['seconds'] for s in ss)<=budget,'拆分课件或增加预算')
    check('game_usable',len(game['items'])>=minimum,'补有效关卡')
    check('extract_problems',all(valid(p['quiz']) for p in points),'无效条目禁止导出')
    if enhanced:
        check('unique_options',all(len(set(p['quiz']['options']))==4 for p in points),'删除重复选项并人工确认')
        check('video_game_alignment',set(i['id'] for i in game['items'])=={s['point_id'] for s in ss if s['kind']=='concept'},'补齐同源关卡')
        check('unique_titles',len(set(p['title'] for p in points))==len(points),'合并重复知识点')
    w=sum(r['status']=='warn' for r in res);f=sum(r['status']=='fail' for r in res)
    return dict(checks=res,score=max(0,100-5*w-20*f),warned=w,failed=f)
def make_game(points,mode):
    return dict(type=mode,generated_by='template',fallback=False,items=[dict(id=p['id'],title=p['title'],summary=p['summary'],**p['quiz']) for p in points if valid(p['quiz'])])
def run(paths,out,baseline=False,budget=180,single=False,generator='template'):
    start=time.perf_counter(); stages={}
    def tick(n,t):stages[n]=round((time.perf_counter()-t)*1000,3);return time.perf_counter()
    title,pts=parse(paths)
    if single:pts=pts[:1]
    t=tick('parse',start);t=tick('extract',t)
    ss=storyboard(pts);t=tick('storyboard',t)
    g=make_game(pts,'quiz_rush');t=tick('game_script',t)
    if generator=='llm':
        g.update(fallback=True,reason='未配置外部模型；使用离线模板，不发送网络请求')
    qa=gate(pts,ss,g,budget,not baseline,1 if single else 3);t=tick('quality_gate',t)
    iterations=[dict(round=0,score=qa['score'],checks=qa['checks'])]
    if not baseline and not qa['failed']:
        ss=storyboard(pts,True)
        qa=gate(pts,ss,g,budget,True,1 if single else 3)
        iterations.append(dict(round=1,action='根据 reading_speed 重新分配时长；保留要点、易错、目标和例子',score=qa['score'],checks=qa['checks']))
    t=tick('repair',t)
    frames=sum(s['frames'] for s in ss)
    props=dict(title=title,fps=FPS,points=pts,storyboard=ss,frames=frames)
    t=tick('video_script',t)
    result=dict(title=title,version='reconstructed_fixed' if baseline else 'adaptive_v1',knowledge={'points':pts},storyboard=ss,video={'frames':frames,'est_seconds':frames/FPS},game=g,qa=qa,iterations=iterations,stages=stages,elapsed_ms=round((time.perf_counter()-start)*1000,3))
    out.mkdir(parents=True,exist_ok=True)
    def save(n,obj):(out/n).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
    save('workflow.json',result);save('props.json',props)
    print(f'{title} | {result["version"]} | points={len(pts)} frames={frames} seconds={frames/FPS:g} QA={qa["score"]} warnings={qa["warned"]} failures={qa["failed"]} elapsed={result["elapsed_ms"]} ms')
    for row in qa['checks']:print(row['id'],row['status'],row['hint'])
    if qa['failed']:return False
    if not single:
        template=Path(__file__).with_name('game_template.html').read_text()
        for mode,name in [('quiz_rush','courseware_game.html'),('match','match_game.html')]:
            data=make_game(pts,mode)
            (out/name).write_text(template.replace('__DATA__',json.dumps(data,ensure_ascii=False).replace('</','<\\/')),encoding='utf-8')
    return True
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('courseware',nargs='+');p.add_argument('--out',required=True);p.add_argument('--baseline',action='store_true');p.add_argument('--single',action='store_true');p.add_argument('--generator',choices=['template','llm'],default='template');p.add_argument('--render',action='store_true');p.add_argument('--budget',type=int,default=180);a=p.parse_args()
    out=Path(a.out)
    ok=run(a.courseware,out,a.baseline,a.budget,a.single,a.generator)
    if not ok:sys.exit(2)
    if a.render:subprocess.run([sys.executable,str(Path(__file__).with_name('render.py')),str(out)],check=True)
