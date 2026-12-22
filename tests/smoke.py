import os, sys, time, json, tempfile, zipfile, threading, http.server, base64
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
BASE=Path(__file__).resolve().parent.parent
FIREFOX=os.getenv('FIREFOX_BINARY','/tmp/ws-browser/firefox/firefox')
GECKO=os.getenv('GECKODRIVER','/tmp/ws-browser/geckodriver')
class Handler(http.server.BaseHTTPRequestHandler):
 def do_GET(self):
  self.send_response(200)
  if self.path=='/favicon.ico':
   self.send_header('Content-Type','image/png');self.end_headers();self.wfile.write(base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aPhsAAAAASUVORK5CYII='));return
  self.send_header('Content-Type','text/html');self.end_headers();self.wfile.write(f'<html><head><link rel="icon" href="/favicon.ico"><title>{self.path}</title></head><body>{self.path}</body></html>'.encode())
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();localhost=f'http://127.0.0.1:{server.server_port}'
def pack(src,name):
 out=Path(tempfile.gettempdir())/name
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
  for p in src.rglob('*'):
   if p.is_file():z.write(p,p.relative_to(src))
 return str(out)
opts=Options();opts.binary_location=FIREFOX;opts.add_argument('-headless');opts.add_argument('-remote-allow-system-access');opts.set_preference('browser.sessionstore.resume_from_crash',False);opts.set_preference('browser.startup.page',3);opts.set_preference('network.proxy.type',0)
opts.set_preference('extensions.webextensions.uuids',json.dumps({'window-stash@window-stash.addon':'11111111-1111-4111-8111-111111111111','window-lock@window-stash.addon':'22222222-2222-4222-8222-222222222222'}))
d=webdriver.Firefox(options=opts,service=Service(GECKO,log_output='/tmp/ws-gecko.log'));d.set_script_timeout(30)
def js(s,*args):return d.execute_async_script('const done=arguments[arguments.length-1];const args=Array.from(arguments).slice(0,-1);(async()=>{'+s+'})().then(done,e=>done({exception:String(e)}));',*args)
def go_extension():
 d.set_context('chrome')
 u=d.execute_script('return JSON.parse(Services.prefs.getStringPref("extensions.webextensions.uuids"))["window-stash@window-stash.addon"];')
 d.execute_script('gBrowser.selectedBrowser.loadURI(Services.io.newURI(arguments[0]),{triggeringPrincipal:Services.scriptSecurityManager.getSystemPrincipal()});','moz-extension://'+u+'/window-stash.html?view=tab')
 d.set_context('content');time.sleep(2)
def send(kind,**args):
 r=js('return await browser.runtime.sendMessage(args[0]);',{'kind':kind,**args});assert r and r.get('ok'),r;return r['value']
def wait():time.sleep(.7)
def state(master=True):return send('ws:get',windowId=wid,master=master,deleted=True)
try:
 d.install_addon(pack(BASE/'tab-stash-3.4/dist','ws-test.xpi'),temporary=True)
 d.install_addon(pack(BASE/'window-lock','ws-lock-test.xpi'),temporary=True)
 d.install_addon(pack(BASE/'window-count','ws-count-test.xpi'),temporary=True)
 go_extension();time.sleep(3)
 # Dismiss the separate protection and companion prompts in this test.
 send("ws:settings",patch={"protectWindows":False})
 wid=js('return (await browser.windows.getCurrent()).id;');print('Window id',wid,flush=True)
 assert isinstance(wid,int),wid
 ids=js('let w=(await browser.windows.getCurrent()).id;let out=[];for(const x of ["A","B","C","D","E"]){let t=await browser.tabs.create({windowId:w,url:args[0]+"/"+x,active:false});out.push(t.id);}return out;',localhost);wait();print('created',ids,flush=True)
 s=state();g=next(x for x in s['windows'] if x['browserWindow']==wid);gid=g['id'];pages=[e for e in g['entries'] if e['url'].startswith(localhost)];assert [x['url'].split('/')[-1] for x in pages]==list('ABCDE'),pages
 print('tracked five tabs; master data',len(s['windows']),'cached icon count',sum(bool(e['favicon']) for e in pages),flush=True)
 # Closing native tabs preserves their saved entries.
 send('ws:stashNative',windowId=wid,tabId=ids[1]);send('ws:stashNative',windowId=wid,tabId=ids[3]);wait();g=next(x for x in state()['windows'] if x['id']==gid);pages=[e for e in g['entries'] if e['url'].startswith(localhost)];assert [e['live'] for e in pages]==[True,False,True,False,True],pages
 # Insert after C and before D (stored) and E (live).
 t=js('const c=await browser.tabs.get(args[0]);return await browser.tabs.create({windowId:c.windowId,index:c.index+1,openerTabId:c.id,url:args[1]+"/X",active:false});',ids[2],localhost);wait();g=next(x for x in state()['windows'] if x['id']==gid);pages=[e for e in g['entries'] if e['url'].startswith(localhost)];assert [e['url'].split('/')[-1] for e in pages]==list('ABCXDE'),pages;print('native insert with stored-only gap correct',flush=True)
 # Move E to front in native tab bar; verify stored order preservation.
 js('await browser.tabs.move(args[0],{index:1});return true;',ids[4]);wait();g=next(x for x in state()['windows'] if x['id']==gid);pages=[e for e in g['entries'] if e['url'].startswith(localhost)];assert [e['url'].split('/')[-1] for e in pages]==list('EABCXD'),pages;print('native reorder correct',flush=True)
 # Reorder a stored entry and real entry using stash operation.
 D=next(e for e in pages if e['url'].endswith('/D'));E=next(e for e in pages if e['url'].endswith('/E'));A=next(e for e in pages if e['url'].endswith('/A'))
 send('ws:reorder',id=gid,entries=[D['id'],E['id']],before=None);wait();g=next(x for x in state()['windows'] if x['id']==gid);pages=[e for e in g['entries'] if e['url'].startswith(localhost)];print('after stash multireorder',[e['url'].split('/')[-1] for e in pages],flush=True);assert [e['url'].split('/')[-1] for e in pages]==list('ABCXED'),pages
 # Open B without removing stash entry, assert index relative to A/C
 B=next(e for e in pages if e['url'].endswith('/B'));send('ws:open',id=gid,entry=B['id'],background=True);wait();g=next(x for x in state()['windows'] if x['id']==gid);assert next(e for e in g['entries'] if e['id']==B['id'])['live'];urls=js('return (await browser.tabs.query({windowId:args[0]})).map(t=>t.url);',wid);u=[x.split('/')[-1] for x in urls if x.startswith(localhost)];assert u==list('ABCXE'),u;print('restore placed in correct relative position',flush=True)
 # Quick deletion backend/recovery.
 send('ws:delete',id=gid,entries=[D['id']]);g=next(x for x in state()['windows'] if x['id']==gid);assert not any(e['id']==D['id'] for e in g['entries']);delitem=next(e for e in state()['deleted'] if e['entry']['id']==D['id']);send('ws:recover',key=delitem['key']);assert any(e['id']==D['id'] for e in next(x for x in state()['windows'] if x['id']==gid)['entries']);print('delete/recovery correct',flush=True)
 # Duplicate URL independently recorded.
 js('return await browser.tabs.create({windowId:args[0],url:args[1]+"/A",active:false});',wid,localhost);wait();g=next(x for x in state()['windows'] if x['id']==gid);assert len([e for e in g['entries'] if e['url']==localhost+'/A'])==2;print('duplicate URLs preserved',flush=True)
 # Companion handshake and persistent mode snapshot.
 assert send('ws:companion')['available'];send('ws:lock',windowId=wid,mode='current');g=next(x for x in state()['windows'] if x['id']==gid);assert g['mode']=='current' and set(g['protected'])=={e['id'] for e in g['entries'] if e['live']};print('companion handshake + protection snapshot',flush=True)
 # Separate window and master.
 other=js('return await browser.windows.create({url:args[0]+"/other",focused:false});',localhost);wait();s=state();assert any(x['browserWindow']==other['id'] for x in s['windows']);assert len(state(False)['windows'])==1;print('window separation confirmed',flush=True)
 # Browser UI rendered and basic controls present.
 d.switch_to.window(d.window_handles[0]);go_extension();WebDriverWait(d,15).until(lambda x: x.find_elements(By.CLASS_NAME,'ws-tab'))
 assert d.find_element(By.XPATH,'//button[contains(.,"Show Master Tab Stash")]');d.find_element(By.XPATH,'//button[contains(.,"Enable Quick Delete")]').click();WebDriverWait(d,4).until(lambda x:x.find_element(By.CSS_SELECTOR,'dialog[open]'));d.find_element(By.XPATH,'//dialog//button[normalize-space()="Yes"]').click();assert d.find_element(By.XPATH,'//button[contains(.,"Disable Quick Delete")]');d.find_element(By.XPATH,'//button[contains(.,"Disable Quick Delete")]').click();d.find_element(By.XPATH,'//button[@title="Unlock reordering"]').click();assert d.find_element(By.XPATH,'//button[@title="Lock reordering"]');d.find_element(By.XPATH,'//button[@title="Lock reordering"]').click();d.save_screenshot('/tmp/ws-screen.png');print('GUI renders in real Firefox',flush=True)
 print('SMOKE PASS',flush=True)
finally:
 d.quit();server.shutdown()
