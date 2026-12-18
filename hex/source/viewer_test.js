// Run the actual player logic in Node against minimal display stubs.
// No browser, network, or browser profile access.
const fs=require("node:fs"),vm=require("node:vm");
const page=fs.readFileSync(__dirname+"/play.html","utf8");
const rows={proofs:{textContent:page.match(/<script id="proofs" type="application\/json">(.+?)<\/script>/s)[1]}};
const document={getElementById:k=>rows[k]??=( {setAttribute(){}} ),querySelectorAll:()=>[]};
const run=page.match(/<script>\s*("use strict";.*)<\/script>/s)[1];
vm.runInNewContext(run+`
function assert(x){if(!x)throw Error('failed viewer test')}

let reached=new Set(),completions=0,hits=0,spares=0;
assert(JSON.stringify(data)===JSON.stringify(checked));
assert(walk().blue[0]===15 && $('board').innerHTML.includes('Blue d3'));
for(let first of all)if(first!==15){
  for(let second of (first===21?all.filter(i=>![15,20,21].includes(i)):[null])){
    $('reset').onclick();move(first);
    if(second!==null){assert(walk().blue[1]===20);move(second)}
    const {rule,pairs,tags,blue}=walk();
    const table=data[second===null?0:1];
    const [,y,listed]=table.find(row=>row[0].includes(second??first));
    assert(blue.at(-1)===y && pairs.length===listed.length && listed.every(ab=>pairs.includes(ab)));
    reached.add(rule);
    for(const [a,b] of pairs){
       assert(tags[a] && tags[a]===tags[b]);
       for (const v of [a,b]){
         move(v);assert(walk().blue.at(-1)===(v===a?b:a));hits++;
         $('undo').onclick();assert(walk().blue.length===blue.length)
       }
    }
    while(!end){
       let before=walk(),free=all.filter(i=>!before.blue.includes(i)&&!redMoves.includes(i));
       let r=free.find(i=>!before.tags[i])??free.at(-1);
       if(!before.tags[r])spares++;
       assert(free.length>=2);move(r);
       assert(!crossing(redMoves.map(i=>6*(i%6)+Math.floor(i/6))).length)
    }
    assert(crossing(walk().blue).length && $('status').textContent==='Blue connected both edges');
    completions++
  }
}
$('reset').onclick();assert(!redMoves.length && !end);
assert(reached.size===18 && completions===67 && spares>0);
console.log("Viewer logic with display stubs",reached.size,"rules",completions,"games",hits,"mate checks",spares,"spare moves");
`,{document,console,checked:JSON.parse(fs.readFileSync(__dirname+"/pairing.json","utf8"))});
