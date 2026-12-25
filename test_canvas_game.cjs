const fs=require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync('output/canvas_upgrade/canvas_drag_game.html','utf8'),script=html.match(/<script>([\s\S]*?)<\/script>/)[1],data=JSON.parse(script.match(/const DATA=(.*?),canvas=/s)[1]);
class Node{constructor(){this.children=[];this.events={};this.style={};this.textContent='';this.hidden=false}append(x){this.children.push(x)}replaceChildren(){this.children=[]}querySelectorAll(){return this.children}addEventListener(k,f){this.events[k]=f}getBoundingClientRect(){return {left:0,top:0,width:440,height:429}}setPointerCapture(){}}
const nodes={};['stage','step','score','status','fallback','next'].forEach(x=>nodes[x]=new Node());
nodes.stage.getContext=()=>({measureText:s=>({width:s.length*23}),clearRect(){},fillText(){},beginPath(){},roundRect(){},fill(){},stroke(){}});
const document={getElementById:id=>nodes[id],createElement:()=>new Node()};
vm.runInNewContext(script,{document,performance:{now:()=>0}});
function event(x,y){return {clientX:x*440/800,clientY:y*429/780,pointerId:1}}
const stage=nodes.stage;
for(let i=0;i<data.items.length;i++){
 const answer=data.items[i].answer;
 stage.events.pointerdown(event(200,235+answer*86+30));
 stage.events.pointermove(event(350,675));
 stage.events.pointerup(event(350,675));
 assert(nodes.status.textContent.startsWith('回答正确'));
 assert.equal(nodes.next.hidden,false);
 nodes.next.onclick();
}
assert.equal(nodes.step.textContent,'挑战完成');
assert.equal(nodes.score.textContent,'得分 4');
nodes.next.onclick();assert.equal(nodes.step.textContent,'知识点 1 / 4');
nodes.fallback.children[0].onclick();assert.equal(nodes.next.hidden,false);
assert(!/<(?:script|link|img)[^>]+(?:src|href)=["'](?:https?:|\/\/)/i.test(html));
const result={status:'pass',scope:'Node simulated DOM/canvas/pointer events; not real browser',questions:data.items.length,viewport_css_width:440,checks:['drag correct choices','score','restart','accessible buttons','no external HTML resources']};
fs.writeFileSync('output/canvas_upgrade/test_result.json',JSON.stringify(result,null,2));console.log(result)
