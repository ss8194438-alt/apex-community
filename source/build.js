const fs=require('node:fs');
const code=['foundation','enterprise','storage','policy'].map(n=>fs.readFileSync('source/'+n+'.js','utf8')).join('\n');
const page=fs.readFileSync('source/desk.html','utf8');
const data={"samples": [{"task": "check", "answer": "CHANGE_APPROVAL", "elapsed": 0, "prompt": "Which control is missing?"}, {"task": "review", "answer": "A reviewer should check the sample approval record.", "elapsed": 0, "prompt": "What should be reviewed?"}]};
const sample=JSON.stringify(data.samples).replaceAll('<','\\u003c');
const ui=fs.readFileSync('source/panel.js','utf8').replace('/*RESULTS*/',()=>sample);
fs.writeFileSync('patches/Owner-Desk.html',page.replace('/*POLICY*/',()=>code).replace('/*V4UI*/',()=>ui));
