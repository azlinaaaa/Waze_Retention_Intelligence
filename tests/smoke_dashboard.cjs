/* Tests rendering logic with a minimal DOM stub. This is not a browser visual test. */
const fs=require('fs'), path=require('path'), vm=require('vm'), assert=require('assert');
const html=fs.readFileSync(path.join(__dirname,'..','dashboard','index.html'),'utf8');
const embedded=html.match(/<script[^>]+id="data"[^>]*>([\s\S]*?)<\/script>/)[1];
const script=[...html.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g)].at(-1)[1];
const elements=new Map();
const canvas=new Proxy({}, {get:()=>()=>{},set:()=>true});
function get(id){
 if(!elements.has(id)){
   const e={id,value:'',style:{},clientWidth:640,clientHeight:260,textContent:'',_html:'',checkValidity:()=>true,getContext:()=>canvas,click:()=>{}};
   Object.defineProperty(e,'innerHTML',{get:()=>e._html,set:v=>{e._html=v;
     if(id==='content'){
      for(const m of v.matchAll(/<input[^>]*id="([^"]+)"[^>]*>/g)){
       const value=(m[0].match(/value="([^"]*)"/)||[])[1];
       get(m[1]).value=value||'';
      }
      const data=v.match(/id="histdata"[^>]*>([\s\S]*?)<\//);
      if(data)get('histdata').textContent=data[1];
     }
     if(id==='explain'){
       const option=v.match(/<option>([^<]*)<\/option>/);
       get('explainId').value=option?option[1]:'';
     }
   }});
   elements.set(id,e);
 }
 return elements.get(id);
}
get('data').textContent=embedded;
let download=null;
const document={getElementById:get,querySelectorAll:()=>[],createElement:()=>({click(){download=this.download}})};
const context=vm.createContext({document,window:{addEventListener(){},scrollTo(){},devicePixelRatio:1},console,Blob,URL,setTimeout:fn=>fn()});
vm.runInContext(script,context);
const run=x=>vm.runInContext(x,context);
assert.equal(run('stats(filtered()).n'),14999);
assert.equal(run('stats(filtered()).known'),14299);
assert(get('content').innerHTML.includes('14,999'));
get('device').value='Android';run('render()');assert.equal(run('stats(filtered()).n'),5327);
get('device').value='';run('render()');assert.equal(run('stats(filtered()).n'),14999);
for(const name of ['Engagement analysis','Data quality','Customer segments','Model & scoring','Campaign lab']){
 run('go('+JSON.stringify(name)+')');
 assert(get('content').innerHTML.includes('pagehead'));
}
run('go("Model & scoring")');
assert(get('capLabel').textContent.includes('665'));
assert(get('capResult').innerHTML.includes('48.3%'));
get('capacity').value='10';get('capacity').oninput();assert(get('capLabel').textContent.includes('266'));
get('export').onclick();assert.equal(download,'eligible_unknown_scores.csv');
run('go("Campaign lab")');
assert(get('economics').innerHTML.includes('RM 500'));
get('uplift').value='0';get('uplift').oninput();assert(get('economics').innerHTML.includes('RM -2,000'));
get('uplift').value='8';get('uplift').oninput();assert(get('economics').innerHTML.includes('RM 2,000'));
console.log('PASS: JavaScript VM smoke test, 6 page renders, overview/filter counts, capacity calculations, export invocation, campaign scenarios. No real browser/layout assertion.');
