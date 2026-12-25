// Executes the actual inline script with a small DOM test double; not a real browser.
const fs=require('fs'),vm=require('vm'),assert=require('assert');
class Node {
 constructor(tag){this.tag=tag;this.children=[];this.disabled=false;this.textContent='';this.className='';this.style={};this.classList={add:x=>{this.className+=' '+x},remove:x=>{this.className=this.className.split(' ').filter(y=>x!==y).join(' ')}}}
 append(...nodes){this.children.push(...nodes)}
 replaceChildren(...nodes){this.children=nodes}
 querySelectorAll(tag){return this.children.flatMap(c=>[...(c.tag===tag?[c]:[]),...c.querySelectorAll(tag)])}
}
let results=[];
for (const mode of ['courseware_game','match_game']){
 const html=fs.readFileSync('output/stack/'+mode+'.html','utf8');const code=html.match(/<script>([\s\S]*?)<\/script>/)[1];
 const data=JSON.parse(code.match(/const data=(.*?);const \$/s)[1]);const map={};const doc={getElementById:id=>map[id]??(map[id]=new Node('div')),createElement:t=>new Node(t)};
 const context=vm.createContext({document:doc,Math});vm.runInContext(code,context);
 let card=map.card;let buttons=()=>card.querySelectorAll('button');
 if(mode==='courseware_game'){
  // First answer deliberately wrong, then correct remaining, then correct retry.
  for(let k=0;k<data.items.length;k++){
   const q=data.items[k],opts=buttons();const ans=q.options[q.answer];let choice=opts.find(b=>k===0?b.textContent.slice(3)!==ans:b.textContent.slice(3)===ans);
   choice.onclick();assert(opts.at(-1).disabled===false);opts.at(-1).onclick();
  }
  assert(card.children[0].textContent.includes('错题回炉'));let q=data.items[0],opts=buttons();opts.find(b=>b.textContent.slice(3)===q.options[q.answer]).onclick();opts.at(-1).onclick();assert(card.children[0].textContent==='学习完成');assert(card.children[1].textContent.includes('3 / 4'));
 }else{
  for(const q of data.items){let bs=buttons();bs.find(b=>b.textContent===q.title).onclick();bs.find(b=>b.textContent===q.summary).onclick()}
  assert(card.children[0].textContent==='学习完成');
 }
 const external=[...html.matchAll(/(?:src|href)\s*=\s*["'](?:https?:|\/\/)/gi)].length;assert.equal(external,0);
 results.push({mode,bytes:Buffer.byteLength(html),inline_scripts:(html.match(/<script>/g)||[]).length,external,items:data.items.length,answers_visible:'yes: embedded JSON',mobile_css:/max-width:500px/.test(html),test:'PASS (Node DOM test double; real browser not available)'});
}
console.log(JSON.stringify(results,null,2));fs.writeFileSync('output/game_tests.json',JSON.stringify(results,null,2))
