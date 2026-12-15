// Shared hand-drawn doodle stickers for Motion Studio (classic script so it works from file://).
// Each doodle draws in a unit box (-1..1). drawDoodle adds the white sticker border and outline.
(function(){
const PALETTES = {
  // colours from the reference Reel
  reel:  { ink:'#3b2a24', fill:'#f7efe6', accent:'#b86a4b', rose:'#c4708a', gold:'#e7b35a', blush:'#e8b9a8', cream2:'#f4d9c8' },
  // Makeovers by Ligia: brand gold (#D4B478) with soft blush and warm brown outline
  ligia: { ink:'#4a3728', fill:'#fffaf2', accent:'#d4b478', rose:'#d98c8c', gold:'#d4b478', blush:'#eccfc3', cream2:'#f7e9dc' },
};
let P = PALETTES.reel;
const DOODLES = {
  bulb(c){ c.beginPath(); c.arc(0,-0.25,0.55,Math.PI*0.8,Math.PI*2.2); c.lineTo(0.25,0.45); c.lineTo(-0.25,0.45); c.closePath(); fs(c);
    line(c,[[-0.25,0.6],[0.25,0.6]]); line(c,[[-0.18,0.75],[0.18,0.75]]); line(c,[[-0.15,0.4],[-0.1,0],[0,0.1],[0.1,0],[0.15,0.4]]); },
  heart(c){ c.beginPath(); c.moveTo(0,0.7); c.bezierCurveTo(-1,0,-0.7,-0.8,0,-0.35); c.bezierCurveTo(0.7,-0.8,1,0,0,0.7); fs(c); },
  star(c){ c.beginPath(); for(let i=0;i<10;i++){ const r=i%2?0.38:0.85, a=-Math.PI/2+i*Math.PI/5; c.lineTo(Math.cos(a)*r,Math.sin(a)*r);} c.closePath(); fs(c); },
  play(c){ rr(c,-0.85,-0.6,1.7,1.2,0.3); c.fillStyle=P.accent; c.fill(); c.stroke();
    c.beginPath(); c.moveTo(-0.25,-0.32); c.lineTo(0.38,0); c.lineTo(-0.25,0.32); c.closePath(); c.fillStyle=P.fill; c.fill(); c.stroke(); },
  picture(c){ rr(c,-0.8,-0.65,1.6,1.3,0.08); fs(c); rr(c,-0.62,-0.48,1.24,0.96,0.04); c.stroke();
    line(c,[[-0.62,0.4],[-0.2,-0.1],[0.1,0.2],[0.3,0],[0.62,0.35]]); c.beginPath(); c.arc(0.3,-0.25,0.1,0,7); c.stroke(); },
  leaf(c){ line(c,[[0,0.9],[0,-0.8]]); for(let i=0;i<4;i++){ const y=0.5-i*0.38, s=0.55-i*0.08;
    for(const d of [-1,1]){ c.beginPath(); c.moveTo(0,y); c.quadraticCurveTo(d*s,y-0.05,d*s*0.9,y-0.4); c.quadraticCurveTo(d*s*0.2,y-0.35,0,y); fs(c);} } },
  cursor(c){ c.beginPath(); c.moveTo(-0.5,-0.8); c.lineTo(-0.5,0.55); c.lineTo(-0.15,0.25); c.lineTo(0.1,0.8); c.lineTo(0.3,0.7); c.lineTo(0.05,0.15); c.lineTo(0.5,0.15); c.closePath(); fs(c); },
  rainbow(c){ for(let i=0;i<4;i++){ const r=0.9-i*0.18; c.beginPath(); c.arc(0,0.45,r,Math.PI,0); c.lineWidth=0.14; c.strokeStyle=[P.blush,P.cream2,P.blush,P.cream2][i]; c.stroke(); }
    c.lineWidth=0.05; c.strokeStyle=P.ink; c.beginPath(); c.arc(0,0.45,0.97,Math.PI,0); c.stroke(); c.beginPath(); c.arc(0,0.45,0.28,Math.PI,0); c.stroke(); },
  question(c){ c.lineWidth=0.18; c.strokeStyle=P.fill; qpath(c); c.stroke(); c.lineWidth=0.05; c.strokeStyle=P.ink; qpath(c); c.stroke();
    c.beginPath(); c.arc(0,0.72,0.1,0,7); fs(c); },
  sparkle(c){ c.beginPath(); for(let i=0;i<8;i++){ const r=i%2?0.18:0.9, a=i*Math.PI/4; c.lineTo(Math.cos(a)*r,Math.sin(a)*r);} c.closePath(); fs(c); },
  brain(c){ c.beginPath(); const pts=[[-0.7,0.1],[-0.75,-0.3],[-0.45,-0.65],[0,-0.7],[0.45,-0.65],[0.75,-0.3],[0.7,0.1],[0.45,0.45],[0,0.5],[-0.45,0.45]];
    pts.forEach((p,i)=>{ const q=pts[(i+1)%pts.length]; if(!i) c.moveTo(...p); c.quadraticCurveTo(p[0]*1.25,p[1]*1.25,q[0],q[1]); }); fs(c);
    line(c,[[0,-0.7],[0,0.5]]); line(c,[[-0.5,-0.3],[-0.25,-0.15],[-0.45,0.1]]); line(c,[[0.5,-0.3],[0.25,-0.15],[0.45,0.1]]); line(c,[[-0.15,0.5],[-0.2,0.85],[0.2,0.85],[0.15,0.5]]); },
  link(c){ for(const d of [-1,1]){ rr(c,d*0.32-0.42,-0.28,0.84,0.56,0.28); c.lineWidth=0.18; c.strokeStyle=P.fill; c.stroke(); c.lineWidth=0.05; c.strokeStyle=P.ink; c.stroke(); } },
  flower(c){ for(let i=0;i<6;i++){ c.save(); c.rotate(i*Math.PI/3); c.beginPath(); c.ellipse(0,-0.48,0.22,0.36,0,0,7); fs(c); c.restore(); } c.beginPath(); c.arc(0,0,0.22,0,7); c.fillStyle=P.gold; c.fill(); c.stroke(); },
  bolt(c){ c.beginPath(); [[0.15,-0.9],[-0.45,0.1],[-0.05,0.1],[-0.2,0.9],[0.45,-0.15],[0.05,-0.15]].forEach((p,i)=>i?c.lineTo(...p):c.moveTo(...p)); c.closePath(); fs(c); },
  smile(c){ c.beginPath(); c.arc(0,0,0.8,0,7); fs(c); c.beginPath(); c.arc(-0.28,-0.2,0.07,0,7); c.arc(0.28,-0.2,0.07,0,7); c.fillStyle=P.ink; c.fill(); c.beginPath(); c.arc(0,0.05,0.42,0.2,Math.PI-0.2); c.stroke(); },
  lips(c){ c.beginPath(); c.moveTo(-0.85,0); c.bezierCurveTo(-0.5,-0.55,-0.15,-0.45,0,-0.25); c.bezierCurveTo(0.15,-0.45,0.5,-0.55,0.85,0); c.bezierCurveTo(0.45,0.6,-0.45,0.6,-0.85,0); c.fillStyle=P.rose; c.fill(); c.stroke(); line(c,[[-0.85,0],[0,0.08],[0.85,0]]); },
  brush(c){ c.save(); c.rotate(-0.6); rr(c,-0.1,-0.1,0.2,1,0.05); fs(c); c.beginPath(); c.moveTo(-0.14,-0.1); c.quadraticCurveTo(-0.25,-0.6,0,-0.95); c.quadraticCurveTo(0.25,-0.6,0.14,-0.1); c.closePath(); c.fillStyle=P.accent; c.fill(); c.stroke(); c.restore(); },
};
function fs(c){ c.fillStyle=P.fill; c.fill(); c.stroke(); }
function line(c,pts){ c.beginPath(); pts.forEach((p,i)=>i?c.lineTo(...p):c.moveTo(...p)); c.stroke(); }
function rr(c,x,y,w,h,r){ c.beginPath(); c.roundRect(x,y,w,h,r); }
function qpath(c){ c.beginPath(); c.arc(0,-0.35,0.4,Math.PI*1.1,Math.PI*2.35); c.quadraticCurveTo(0,0.05,0,0.4); }

function drawDoodle(ctx, name, x, y, size, rot=0, palette){
  const saved=P; if (palette) P=Object.assign({},PALETTES.reel,palette);
  const fn = DOODLES[name] || DOODLES.star;
  ctx.save(); ctx.translate(x,y); ctx.rotate(rot); ctx.scale(size,size);
  ctx.lineJoin='round'; ctx.lineCap='round';
  // white sticker border via shadow-ish outline: draw once fat and white, then real
  ctx.save(); ctx.shadowColor='rgba(0,0,0,.25)'; ctx.shadowBlur=12/size*0.5; ctx.shadowOffsetY=3/size;
  ctx.lineWidth=0.24; ctx.strokeStyle='#fff'; fn(ctx); ctx.restore();
  ctx.lineWidth=0.07; ctx.strokeStyle=P.ink; fn(ctx);
  ctx.restore(); P=saved;
}

window.MSDoodles = { DOODLES, drawDoodle, PALETTES, names: Object.keys(DOODLES) };
})();
