const fs=require("fs"), vm=require("vm"), assert=require("assert");
class FakeNode {constructor(){this.children=[];this.textContent="";} append(...nodes){this.children.push(...nodes)} replaceChildren(...nodes){this.children=nodes} }
const ctx={document:{createElement:()=>new FakeNode(),getElementById:()=>({dataset:{},querySelector:()=>null})},Node:FakeNode,fetch:()=>new Promise(()=>{}),setInterval:()=>{},URL,console};
vm.runInNewContext(fs.readFileSync("site/streaming.js","utf8")+"\nthis.renderEvaluation=evaluate;",ctx);
const d=JSON.parse(fs.readFileSync("psl-report/evidence/local-model.json","utf8"));
const host=new FakeNode();
ctx.renderEvaluation(host,d);
const metrics=host.children[1].children.map(n=>n.children[0].textContent);
assert.deepStrictEqual(metrics,["71.4%","60.0%","14.3%","8.3%"]);
console.log("Streaming UI: real model and baseline metrics rendered without NaN");
