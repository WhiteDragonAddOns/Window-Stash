import os,time,json,tempfile,zipfile,threading,http.server
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service
BASE=Path(__file__).resolve().parent.parent
FIREFOX=os.getenv('FIREFOX_DEV_BINARY','/tmp/ws-browser/devedition/firefox/firefox');GECKO=os.getenv('GECKODRIVER','/tmp/ws-browser/geckodriver');os.environ['MOZ_REMOTE_ALLOW_SYSTEM_ACCESS']='1'
class Handler(http.server.BaseHTTPRequestHandler):
 def do_GET(self):
  self.send_response(200);self.send_header('Content-Type','text/html');self.end_headers();self.wfile.write(f'<title>{self.path}</title><p>{self.path}</p>'.encode())
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_port}'
profile=tempfile.mkdtemp(prefix='ws-restart-profile-')
def pack(src,name):
 out=Path(tempfile.gettempdir())/name
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
  for p in src.rglob('*'):
   if p.is_file():z.write(p,p.relative_to(src))
 return str(out)
def launch():
 opts=Options();opts.binary_location=FIREFOX;opts.add_argument('-headless');opts.add_argument('-remote-allow-system-access');opts.add_argument('-profile');opts.add_argument(profile)
 for k,v in {'xpinstall.signatures.required':False,'browser.startup.page':3,'browser.sessionstore.restore_on_demand':True,'browser.sessionstore.resume_from_crash':True,'browser.sessionstore.interval':1000,'browser.warnOnQuit':False,'network.proxy.type':0,'browser.startup.homepage_override.mstone':'ignore','browser.shell.checkDefaultBrowser':False}.items():opts.set_preference(k,v)
 d=webdriver.Firefox(options=opts,service=Service(GECKO,log_output='/tmp/ws-restart-gecko.log'));d.set_script_timeout(45);return d
def go(d,new=True):
 old=set(d.window_handles);d.switch_to.window(d.window_handles[0]);d.set_context('chrome');u=d.execute_script('return JSON.parse(Services.prefs.getStringPref("extensions.webextensions.uuids"))["window-stash@window-stash.addon"];');assert u,u
 if new:d.execute_script('gBrowser.selectedTab=gBrowser.addTab(arguments[0],{triggeringPrincipal:Services.scriptSecurityManager.getSystemPrincipal()});','moz-extension://'+u+'/window-stash.html?view=tab')
 else:d.execute_script('gBrowser.selectedBrowser.loadURI(Services.io.newURI(arguments[0]),{triggeringPrincipal:Services.scriptSecurityManager.getSystemPrincipal()});','moz-extension://'+u+'/window-stash.html?view=tab')
 d.set_context('content');time.sleep(2)
 if new:
  difference=set(d.window_handles)-old
  if difference:d.switch_to.window(next(iter(difference)))
  else:
   for handle in d.window_handles:
    d.switch_to.window(handle)
    if d.current_url.startswith('moz-extension://') and 'window-stash.html' in d.current_url:break
def js(d,s,*args):return d.execute_async_script('const done=arguments[arguments.length-1];const args=Array.from(arguments).slice(0,-1);(async()=>{'+s+'})().then(done,e=>done({exception:String(e)}));',*args)
def send(d,kind,**kw):
 r=js(d,'return await browser.runtime.sendMessage(args[0]);',{'kind':kind,**kw});assert r and r.get('ok'),r;return r['value']
def snap(d):return send(d,'ws:get',windowId=js(d,'return (await browser.windows.getCurrent()).id;'),master=True,deleted=True)
d=None
try:
 d=launch();print('launch test profile',profile,flush=True)
 print('install old main',d.install_addon(str(BASE/'release/window-stash-0.2.0.xpi'),temporary=False),flush=True)
 print('install lock',d.install_addon(pack(BASE/'window-lock','ws-restart-lock.xpi'),temporary=False),flush=True)
 go(d,new=False);send(d,'ws:settings',patch={'protectWindows':False});wid=js(d,'return (await browser.windows.getCurrent()).id;');print('setup',wid,flush=True)
 raw=js(d,'let results=[];for(const name of ["none","all","current"]){const w=await browser.windows.create({url:args[0]+"/"+name+"/a",focused:false});let ids=[w.tabs[0].id];for(const x of ["b","c","d"]){const t=await browser.tabs.create({windowId:w.id,url:args[0]+"/"+name+"/"+x,active:false});ids.push(t.id);}results.push({name,windowId:w.id,ids});}return results;',origin);time.sleep(2);print('windows',raw,flush=True)
 assert isinstance(raw,list),raw
 ids_by_name={x['name']:x for x in raw}
 # Simulate stored-only tab in all and current groups before locking.
 send(d,'ws:stashNative',windowId=ids_by_name['all']['windowId'],tabId=ids_by_name['all']['ids'][3]);send(d,'ws:stashNative',windowId=ids_by_name['current']['windowId'],tabId=ids_by_name['current']['ids'][3]);time.sleep(1)
 send(d,'ws:lock',windowId=ids_by_name['all']['windowId'],mode='all');send(d,'ws:lock',windowId=ids_by_name['current']['windowId'],mode='current')
 # Add an extra tab after current-mode snapshot. It must disappear after restart.
 js(d,'return await browser.tabs.create({windowId:args[0],url:args[1]+"/current/after",active:true});',ids_by_name['current']['windowId'],origin);time.sleep(2)
 s=snap(d);expected={}
 for name in ids_by_name:
  w=next(w for w in s['windows'] if w['browserWindow']==ids_by_name[name]['windowId']);expected[name]={'id':w['id'],'mode':w['mode'],'saved':len(w['entries']),'protected':len(w['protected'])};print(name,expected[name],flush=True)
 send(d,'ws:settings',patch={'protectWindows':True});time.sleep(1)
 oldg=js(d,'return (await browser.tabs.query({windowId:args[0]})).find(t=>t.url.endsWith("/window-stash/protection.html"));',ids_by_name['current']['windowId'])
 assert oldg and oldg['hidden'],oldg
 before_upgrade=send(d,'ws:export')
 d.install_addon(pack(BASE/'tab-stash-3.4/dist','ws-upgrade.xpi'),temporary=False)
 time.sleep(2);go(d,new=False);s=snap(d)
 recovery=js(d,'return await browser.storage.local.get(["windowStash.v1","windowStash.lastGood.v1","windowStash.storageVersion.v1","windowStash.updateBackup.v1"]);')
 assert recovery['windowStash.updateBackup.v1']['data']==before_upgrade,recovery
 assert recovery['windowStash.lastGood.v1']==recovery['windowStash.v1'],recovery
 assert recovery['windowStash.storageVersion.v1']=='0.2.1',recovery
 assert send(d,'ws:exportUpdateBackup')==before_upgrade
 print('PRE-UPDATE BACKUP PASS: exact old state, mirror and version verified',flush=True)
 for name,x in expected.items():
  current=next(w for w in s['windows'] if w['id']==x['id'])
  assert len(current['entries'])==x['saved'] and current['mode']==x['mode'],current
 newg=js(d,'return (await browser.tabs.query({windowId:args[0]})).filter(t=>t.url.endsWith("/window-stash/protection.html"));',ids_by_name['current']['windowId'])
 assert len(newg)==1 and not newg[0]['hidden'] and newg[0]['groupId']>=0,newg
 print('UPGRADE PASS: exactly one counter (old ID',oldg['id'],'new ID',newg[0]['id'],'); stored entries and locks preserved',flush=True)
 d.quit();d=None;time.sleep(2);d=launch();time.sleep(12);go(d);s=snap(d)
 for name,x in expected.items():
  w=next(w for w in s['windows'] if w['id']==x['id']);live=[e for e in w['entries'] if e['live']];print('RESTART',name,'live',len(live),'saved',len(w['entries']),'mode',w['mode'],[e['url'] for e in live],flush=True)
  assert w['mode']==x['mode'] and len(w['entries'])==x['saved'],w
  assert len(live)==(1 if name=='none' else x['saved'] if name=='all' else x['protected']),w
 assert send(d,'ws:companion')['available']
 for name,x in expected.items():
  w=next(w for w in s['windows'] if w['id']==x['id'])
  guards=js(d,'return (await browser.tabs.query({windowId:args[0]})).filter(t=>t.url.endsWith("/window-stash/protection.html"));',w['browserWindow'])
  assert len(guards)==(0 if name=='all' else 1),guards
  if guards:
   assert not guards[0]['hidden'] and not guards[0]['discarded'] and guards[0]['groupId']>=0,guards
   group=js(d,'return await browser.tabGroups.get(args[0]);',guards[0]['groupId'])
   count=sum(not e['live'] for e in w['entries'])
   assert group['title']==str(count)+' Tabs Stashed' and group['color']=='blue' and group['collapsed'],group
   all_tabs=js(d,'return await browser.tabs.query({windowId:args[0]});',w['browserWindow'])
   assert guards[0]['index']==len(all_tabs)-1,all_tabs
 print('REAL RESTART PASS, guard restored or recreated exactly once',flush=True)
 send(d,'ws:settings',patch={'protectWindows':False})
finally:
 if d:d.quit()
 server.shutdown()
