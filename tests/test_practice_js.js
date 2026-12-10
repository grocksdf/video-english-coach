/* Optional Node.js smoke test for browser-only review functions.
   Run: node tests/test_practice_js.js /path/to/vocab_practice.html */
const fs=require('fs');
const vm=require('vm');
const assert=require('assert');
const page=fs.readFileSync(process.argv[2],'utf8');
const js=page.match(/<script>\s*([\s\S]*?)\s*<\/script>/)[1];
const nodes=new Map();
class El{
 constructor(id){this.id=id;this.listeners={};this.dataset={};this.style={};this.hidden=false;this.textContent='';this.value='';this.files=null;}
 addEventListener(evt,fn){this.listeners[evt]=fn;}
 querySelectorAll(sel){if(this.id==='grades'&&sel==='button')return [0,1,2].map(n=>{const b=get('grade-'+n);b.dataset.grade=n;return b;});return [];}
 focus(){}scrollIntoView(){}
 click(){if(this.listeners.click)this.listeners.click({target:this});}
}
function get(id){if(!nodes.has(id))nodes.set(id,new El(id));return nodes.get(id);}
get('mode').value='due';get('limit').value='5';
const storage=new Map();
const context={
 document:{getElementById:get,body:{appendChild(){}},createElement:()=>new El('download')},
 localStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v)},
 window:{},
 console,Math,Date,JSON,Number,String,Object,Array,RegExp,Set,Map,
 setTimeout:fn=>fn(),Blob:class{},URL:{createObjectURL(){return 'blob:fake';},revokeObjectURL(){}},
 confirm:()=>true
};
vm.createContext(context);vm.runInContext(js,context,{timeout:1000});
assert.strictEqual(Number(get('new').textContent),20);
get('start').click();assert.strictEqual(get('practice').style.display,'block');
get('attempt').value='test';get('reveal').click();
assert.strictEqual(get('grades').hidden,false);
get('grade-2').click();
const record=JSON.parse(storage.get('video-vocab-preview-progress-v2'));
const first=Object.values(record.items)[0];
assert.strictEqual(first.stage,1);assert.strictEqual(first.attempts,1);assert.strictEqual(first.successes,1);
const day=new Date();day.setDate(day.getDate()+1);
const iso=[day.getFullYear(),String(day.getMonth()+1).padStart(2,'0'),String(day.getDate()).padStart(2,'0')].join('-');
assert.strictEqual(first.due,iso,'First successful recall must be due tomorrow');
get('reveal').click();get('grade-0').click();
assert.strictEqual(get('practice').style.display,'block');
console.log('PASS: page initializes, displays questions, grades recall, schedules next-day review and requeues forgotten cards');
