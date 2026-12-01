/* 0.54.0 Kreuzungsflächen: lädt jpBuild/jpFaces direkt aus gpu/src.html (Block zwischen JPALGO-Markern), damit Test und Spiel denselben Code nutzen */
const fs=require('fs'), path=require('path');
const src=fs.readFileSync(path.join(__dirname,'../gpu/src.html'),'utf8'), a=src.indexOf('/*JPALGO*/'), b=src.indexOf('/*JPALGO_END*/');
module.exports=new Function(src.slice(a,b)+'; return {jpBuild, jpFaces};')();
