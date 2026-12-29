import base64,sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page();g.set_default_timeout(300000);g.on('pageerror',lambda e:print('ERR',e));g.goto('http://localhost:8130/conv.html');g.wait_for_function('window.ok')
    def sv(n,r):open('/home/claude/src/sol/out/'+n+'.glb','wb').write(base64.b64decode(r.pop('d')));print(n,r)
    for f,n in [('Military_Male_01','sm002'),('Military_Male_03','sm004'),('Military_Male_04','sm005'),('Military_Male_05','sm022')]:sv(n,g.evaluate(f"conv('{f}')"))
    sv('arme',g.evaluate("conv('Military_Male_01',1)"));sv('anim',g.evaluate("anim([['m_idle_neutral_01','Idle'],['m_idle_look_around_01','Look'],['m_walk_neutral_01','Walk'],['m_run_neutral_01','Run'],['m_crouch_idle','Crouch']])"));b.close()
