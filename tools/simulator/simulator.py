#!/usr/bin/env python3
"""Simulator: spielt Einsätze auf einem nachgebildeten Handy (844x390, Finger) mit einem Testspieler.
Aufruf:  python3 simulator.py 0,7,17 --befehl 0|1|beide --bilder 6 --aus ordner --url http://localhost:8123/index.html
Vorher im Spielordner:  python3 -m http.server 8123
Braucht: pip install playwright pillow; playwright install chromium"""
import argparse,json,os,time
from playwright.sync_api import sync_playwright
a=argparse.ArgumentParser();a.add_argument('m');a.add_argument('--befehl',default='0');a.add_argument('--bilder',type=int,default=0);a.add_argument('--aus',default='/tmp/simulator');a.add_argument('--url',default='http://localhost:8123/index.html');a.add_argument('--sek',type=int,default=260);a.add_argument('--kam',type=int,default=0);a.add_argument('--lage',default='');a=a.parse_args()
os.makedirs(a.aus,exist_ok=True);bot=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'bot.js')).read()
L=[]
for t in a.m.split(','):
    x=t.split('-');L+=range(int(x[0]),int(x[-1])+1)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True).new_page();g.set_default_timeout(600000)
    g.on('pageerror',lambda e:print('FEHLER',str(e)[:500],(e.stack or '')[:600],flush=True));g.on('console',lambda m:print('LOG',m.text[:500],flush=True) if m.type=='error' else None)
    g.goto(a.url+'#test');g.wait_for_function("window.__&&__.mode==='menu'");g.evaluate("()=>{"+bot+"}");a.lage and g.evaluate("window.__lage="+a.lage)
    for i in L:
        for bef in([0,1] if a.befehl=='beide' else [int(a.befehl)]):
            t=time.time();g.evaluate("async([i,b,s,k])=>{window.__noR=1;__.save.set.kam=k;await __.start(i);await new Promise(r=>setTimeout(r,60));__.begin(i);__.g.intro=99;__.update(.05);__.update(.05);window.bot=new Bot({befehl:b,max:s})}",[i,bef,a.sek,a.kam])
            n=0;ende=False
            while not ende:
                ende=g.evaluate("s=>bot.lauf(s)",12 if a.bilder else 60)
                if n<a.bilder and not ende:
                    g.evaluate("window.__noR=0");g.wait_for_timeout(900);g.screenshot(path=f'{a.aus}/m{i+1:02}_{bef}_{n}.png');g.evaluate("window.__noR=1");n+=1
            r=g.evaluate("bot.bericht()");f=r.pop('funk');r['funkzahl']=len(f);print(json.dumps(r,ensure_ascii=False),f'({time.time()-t:.0f} s)',flush=True)
            open(f'{a.aus}/funk_{i+1:02}_{bef}.txt','w').write('\n'.join(f'{q[0]:>4} {q[1]}: {q[2]}' for q in f))
    b.close()
