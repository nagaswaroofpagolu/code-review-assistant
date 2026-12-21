import { spawn } from 'node:child_process';
import { chromium } from 'playwright';
import assert from 'node:assert/strict';
export {assert};
export async function smoke({command,args,base,ready,run}){
 const proc=spawn(command,args,{env:process.env,stdio:'inherit'});
 let browser;
 try{
  let started=false;for(let n=0;n<90;n++){
   if(proc.exitCode!==null)throw Error('Backend exited '+proc.exitCode);
   try{const r=await fetch(base+ready);if(r.ok){started=true;break}}catch{}
   await new Promise(r=>setTimeout(r,1000));
  }
  if(!started)throw Error('Backend did not become ready.');
  browser=await chromium.launch({headless:true});
  const page=await browser.newPage({viewport:{width:1440,height:1000}});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  page.on('dialog',dialog=>dialog.accept());
  await page.goto(base);
  await run(page);
  assert.deepEqual(errors,[],'Uncaught browser errors');
  console.log('PASS: browser smoke test');
 }finally{
  if(browser)await browser.close();
  proc.kill();
 }
}
