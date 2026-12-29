import sys,json;sys.path.insert(0,'/tmp/t');from r import run
def f(g):
    g.wait_for_function("window.__&&__.mode==='menu'",timeout=120000)
    r=g.evaluate("""async()=>{const B=await import('./js/build.js'),G=await import('./js/gun.js'),D=await import('./js/data.js'),o={};const dump=(gr)=>{const L=[];gr.updateMatrixWorld(true);gr.traverse(m=>{if(!m.isMesh)return;const g=m.geometry,P=[...g.attributes.position.array].map(v=>+v.toFixed(5)),C=g.attributes.color?[...g.attributes.color.array].map(v=>+v.toFixed(3)):null;L.push({m:m.userData.mat||'?',teil:m.parent.userData.teil||'',P,C,I:g.index?[...g.index.array]:null})});return L};
     for(const[k,c]of[['truck'],['jeep'],['panzer','#7d8267']]){B.vehicle.rad=[];o[k]=dump(B.vehicle(k,c));o[k+'_rad']=B.vehicle.rad;B.vehicle.rad=null}
     for(const r of D.RIFLES)for(const sd of[0,1]){const g=G.makeGun(r,D.SCOPES[1],sd);g.children.forEach((c,i)=>c.userData.teil=['koerper','bolt','mag'][i]||'x');o[r.id+(sd?'_sd':'')]=dump(g);o[r.id+(sd?'_sd':'')+'_tip']=g.userData.tip.position.toArray()}await __.start(0);__.begin(0);const m=__.g.men.find(m=>m.gun).gun.clone();m.position.set(0,0,0);m.rotation.set(0,0,0);m.scale.setScalar(1);const p=new __.T.Group;p.add(m);o.sturm=dump(p);return o}""")
    json.dump(r,open('/home/claude/src/bl/in/roh.json','w'));print({k:(len(v),sum(len(x['P'])//3 for x in v) if isinstance(v[0],dict) else v) for k,v in r.items()});print({x['m'] for v in r.values() if isinstance(v[0],dict) for x in v})
run(f,400,300,page='index.html#test')
