from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parent
for source,folder,flags in [
 ('stack_queue.md','stack',['--render']),
 ('stack_queue.md','base',['--baseline','--render']),
 ('media_color.md','media',[]),
 ('stack_queue.md','single',['--single','--render'])]:
 subprocess.run([sys.executable,'workflow.py','input/'+source,'--out','output/'+folder,*flags],cwd=root,check=True)
subprocess.run(['node','test_game.cjs'],cwd=root,check=True)
