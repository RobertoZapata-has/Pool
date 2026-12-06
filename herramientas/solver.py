import asyncio, json, sys
from playwright.async_api import async_playwright
JS = r'''
async (ti) => {
 const R=14;
 const clone=bs=>bs.map(b=>({...b}));
 const simulate=(ang,p)=>{
   const c=T.balls[0]; c.vx=Math.cos(ang)*p*1750; c.vy=Math.sin(ang)*p*1750;
   for(let k=0;k<240*14;k++){T.step(1/240); if(T.balls.every(b=>b.in===2||(!b.in&&b.vx===0&&b.vy===0)))break}
   for(const b of T.balls) if(b.in===1) b.in=2;
 };
 T.start(ti); T.clock=0;
 const L=T.L; let used=0; const log=[];
 while(used<25){
   const left=T.balls.filter(b=>!b.cue&&!b.in);
   if(!left.length) break;
   const base=clone(T.balls); const c=base[0];
   const cands=[];
   for(const b of left){
     for(const pk of L.pockets){
       let ux=pk[0]-b.x, uy=pk[1]-b.y; const d=Math.hypot(ux,uy); ux/=d; uy/=d;
       const gx=b.x-ux*2*R, gy=b.y-uy*2*R; const a=Math.atan2(gy-c.y,gx-c.x);
       const pr=T.predict(c,Math.cos(a),Math.sin(a));
       if(!pr||pr.b!==T.balls[T.balls.indexOf(b)]) { /* check by position */ }
       for(const j of [-0.02,0,0.02]) for(const p of [0.4,0.6,0.8,1.0]) cands.push([a+j,p]);
     }
     const a=Math.atan2(b.y-c.y,b.x-c.x); for(const p of [0.5,0.8,1]) cands.push([a,p]);
   }
   for(let k=0;k<40;k++){cands.push([k/40*6.2832,0.7]);cands.push([k/40*6.2832+0.07,1.0])}
   let best=null,bs=-1e9;
   for(const [a,p] of cands){
     T.balls=clone(base); simulate(a,p);
     const sunk=T.balls.filter(b=>!b.cue&&b.in).length-base.filter(b=>!b.cue&&b.in).length;
     const cue=T.balls[0].in?1:0;
     const sc=sunk*10-cue*14-p;
     if(sc>bs){bs=sc;best=[a,p,sunk,cue]}
   }
   T.balls=clone(base); simulate(best[0],best[1]); used++;
   if(T.balls[0].in){ T.balls[0].in=0; T.balls[0].s=1; T.balls[0].x=L.cue[0]; T.balls[0].y=L.cue[1]; used++; }
   T.balls.forEach(b=>{if(!b.in){b.vx=b.vy=0}});
   log.push(best[2]);
 }
 return {id:L.id, limit:L.shots, used, cleared:!T.balls.some(b=>!b.cue&&!b.in), log:log.join('')};
}
'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/hook.html'); await pg.wait_for_timeout(800)
        ids = list(range(18)) if len(sys.argv)<2 else [int(x) for x in sys.argv[1:]]
        for i in ids:
            r = await pg.evaluate(JS, i); print(r, flush=True)
        print(errs); await b.close()
asyncio.run(main())
