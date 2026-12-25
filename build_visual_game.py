import argparse,json,time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--props',required=True);p.add_argument('--out',required=True);p.add_argument('--skill',choices=['canvas-drag'],default='canvas-drag');a=p.parse_args()
start=time.perf_counter();props=json.loads(Path(a.props).read_text(encoding='utf8'))
points=props['points']
items=[dict(id=p['id'],title=p['title'],**p['quiz']) for p in points]
game=dict(skill=a.skill,type='drag_choice',items=items,video_ids=[p['id'] for p in points],generated_by='template')
assert {i['id'] for i in items}==set(game['video_ids']) and all(len(i['options'])==4 and 0<=i['answer']<4 for i in items)
out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
template=Path(__file__).with_name('drag_canvas_template.html').read_text(encoding='utf8')
html=template.replace('__DATA__',json.dumps(game,ensure_ascii=False).replace('</','<\\/'))
(out/'canvas_drag_game.html').write_text(html,encoding='utf8')
(out/'game_payload.json').write_text(json.dumps(game,ensure_ascii=False,indent=2),encoding='utf8')
report=dict(skill=a.skill,items=len(items),bytes=len(html.encode()),build_ms=round((time.perf_counter()-start)*1000,3),external_links=0,answer_visible=True,playability='browser interaction and 440px pending',blind_review='pending')
(out/'game_build.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(report,ensure_ascii=False,indent=2))
