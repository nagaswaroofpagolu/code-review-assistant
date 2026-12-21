import {build} from 'esbuild';
import {mkdir,copyFile,writeFile} from 'node:fs/promises';
await mkdir('static-react',{recursive:true});
await build({entryPoints:['frontend/App.jsx'],bundle:true,minify:true,jsx:'automatic',
  define:{'process.env.NODE_ENV':'"production"'},outfile:'static-react/app.js',target:'es2020',legalComments:'linked'});
await copyFile('frontend/style.css','static-react/style.css');
await writeFile('static-react/index.html','<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>CodeLens · Review Studio</title><link rel="stylesheet" href="/style.css"></head><body><div id="root"></div><script defer src="/app.js"></script></body></html>');
console.log('React app compiled to static-react.');
