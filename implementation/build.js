'use strict';
const fs=require('node:fs'), path=require('node:path');
const file=process.argv[2];
if(!file)throw Error('Provide a new output path outside the checkout.');
const read=name=>fs.readFileSync(path.join(__dirname,name),'utf8').trim();
const code=['motion.js','reader.js','example.js','app.js'].map(read).join('\n');
const html=read('shell.html').replace('/*__BUNDLE__*/',()=>code);
if(html.includes('/*__BUNDLE__*/')||/<\/script/i.test(code))throw Error('Invalid template');
fs.writeFileSync(file,html+'\n',{flag:'wx'});
