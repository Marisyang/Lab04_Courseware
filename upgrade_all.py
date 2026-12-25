from pathlib import Path
import subprocess,sys,json
root=Path(__file__).resolve().parent
def run(*args):subprocess.run([sys.executable,*map(str,args)],cwd=root,check=True)
run('workflow.py','input/stack_queue.md','--out','output/stack','--render')
run('visual_upgrade.py','output/visual_upgrade')
run('build_visual_game.py','--props','output/stack/props.json','--out','output/canvas_upgrade','--skill','canvas-drag')
p=root/'output/stack/workflow.json';data=json.loads(p.read_text(encoding='utf8'))
data['options']={'visual_upgrade':'pillow-animation-stack-intro','game_skill':'canvas-drag','visual_comparison':'output/visual_upgrade','game_output':'output/canvas_upgrade'}
p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
print('生成完成；盲评和浏览器测试需另外进行。')
