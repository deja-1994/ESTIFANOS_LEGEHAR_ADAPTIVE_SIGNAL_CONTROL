from check import *
paths=check()
lines={e.get('id'):e.find('lane').get('shape') for e in net.findall('edge') if not e.get('id').startswith(':')}
nodes=[[n.get('id'),float(n.get('x')),float(n.get('y'))] for n in net.findall('junction') if n.get('id') in ('St.Stephen','St.Joseph','Legehar')]
Path('routes.html').write_text("""<!doctype html><meta charset=utf-8><title>Estifanos to Legehar | Route explorer</title>
<style>body{background:#f2f5f8;color:#142c44;font:16px system-ui;margin:4vw}section{padding:24px;background:white;border-radius:12px}select{padding:9px;max-width:100%;font:inherit}svg{width:100%;margin:25px 0;background:#f6fafb}h1{margin:8px 0}small{color:#15746f;letter-spacing:2px;font-weight:bold}#chain{font:16px/2 monospace;overflow-wrap:anywhere}label{display:inline-block;margin:6px 14px 0 0}b{color:#c44f14}</style>
<small>B44 / FIXED TIME</small><h1>Estifanos to Legehar</h1>
<p>Choose a demand scenario and an origin to inspect scheduled routes. Numbers count vehicles assigned over the full hour.</p>
<section><label>Scenario <select id="sc"></select></label><label>Origin <select id="orig"></select></label><label>Route <select id="rt"></select></label>
<svg id="map" viewBox="0 0 2630 700"></svg><b id="num"></b><p id="chain"></p></section>
<p>Geometry comes from the first lane of each SUMO edge. Orange follows the selected route from the green start to the red end. Junction connectors are schematic. St.Stephen is the model ID for Estifanos. Rebuilt paths are estimates.</p>
<script>const [data,lines,nodes]="""+json.dumps([paths,lines,nodes])+""";
const opt=(el,items)=>el.replaceChildren(...items.map(x=>new Option(x,x)));
const points=id=>lines[id].split(' ').map(x=>x.split(',').map(Number)).map(([x,y])=>[x+10,1180-y]);
const base=Object.keys(lines).map(k=>'<polyline fill="none" stroke="#bacbd5" stroke-width="8" points="'+points(k).join(' ')+'"/>').join('');
let list;
function show(){let [p,n]=list[rt.selectedIndex],xy=p.split(' ').flatMap(points);
map.innerHTML=base+'<polyline fill="none" stroke="#dc5817" stroke-width="11" points="'+xy.join(' ')+'"/>'+nodes.map(([i,x,y])=>'<text x="'+(x+10)+'" y="'+(1120-y)+'" font-size="36" font-weight="bold" text-anchor="middle" stroke="white" stroke-width="8" paint-order="stroke">'+(i==='St.Stephen'?'Estifanos':i)+'</text>').join('')+[xy[0],xy.at(-1)].map(([x,y],i)=>'<circle cx="'+x+'" cy="'+y+'" r="17" stroke="white" stroke-width="4" fill="'+(i?'#af2437':'#008569')+'"/>').join('');
num.textContent=n+' vehicles on this path';chain.textContent=p.split(' ').join(' → ')}
function filter(){list=data[sc.value].filter(([p])=>orig.value==='All'||p.split(' ')[0]===orig.value);opt(rt,list.map(([p,n],i)=>(i+1)+'. '+p.split(' ')[0]+' → '+p.split(' ').at(-1)+' ('+n+')'));show()}
opt(sc,Object.keys(data));opt(orig,['All',...new Set(data.current.map(([p])=>p.split(' ')[0]))]);sc.onchange=orig.onchange=filter;rt.onchange=show;filter()</script>""",encoding='utf-8')
