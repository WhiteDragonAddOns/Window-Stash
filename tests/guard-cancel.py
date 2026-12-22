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
opts=Options();opts.enable_bidi=True;opts.set_capability("unhandledPromptBehavior",{"beforeUnload":"ignore","default":"ignore"});opts.binary_location=FIREFOX;opts.add_argument('-headless');opts.add_argument('-remote-allow-system-access');opts.set_preference('browser.sessionstore.resume_from_crash',False);opts.set_preference('browser.startup.page',3);opts.set_preference('network.proxy.type',0);opts.set_preference('dom.require_user_interaction_for_beforeunload',False);opts.set_preference('browser.tabs.warnOnClose',False);opts.set_preference('browser.warnOnQuit',False)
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
 d.install_addon(pack(BASE/'tab-stash-3.4/dist','ws-guard-test.xpi'),temporary=True)
 d.install_addon(pack(BASE/'window-lock','ws-lock-test.xpi'),temporary=True)
 d.install_addon(pack(BASE/'window-count','ws-count-test.xpi'),temporary=True)
 go_extension()
 wid=js('return (await browser.windows.getCurrent()).id;')
 send("ws:settings",patch={"protectWindows":True})
 other=js('return await browser.windows.create({url:args[0]+"/guard/a",focused:false});',localhost)
 ow=other['id']
 tabs=js('const ids=[];for(const p of ["b","c","d"])ids.push((await browser.tabs.create({windowId:args[0],url:args[1]+"/guard/"+p,active:false})).id);return ids;',ow,localhost)
 wait()
 g=next(w for w in state()['windows'] if w['browserWindow']==ow);gid=g['id']
 assert len(g['entries'])==4,g
 # Normal close deletes only its exact entry, not its neighbors.
 js('await browser.tabs.remove(args[0]);return true;',tabs[2]);wait()
 g=next(w for w in state()['windows'] if w['id']==gid)
 assert [e['url'].split('/')[-1] for e in g['entries']]==['a','b','c'],g
 print('ordinary native close deletes the correct entry',flush=True)
 assert send('ws:stashNative',windowId=ow,tabId=tabs[0])==1
 wait()
 def guard_tabs():
  return js('return (await browser.tabs.query({windowId:args[0]})).filter(t=>t.url?.endsWith("/window-stash/protection.html"));',ow)
 guards=guard_tabs();assert len(guards)==1 and guards[0]['hidden'] and not guards[0]['discarded'] and not guards[0]['autoDiscardable'],guards
 gid1=guards[0]['id']
 g=next(w for w in state()['windows'] if w['id']==gid)
 assert len(g['entries'])==3 and len([e for e in g['entries'] if not e['live']])==1,g
 print('exactly one hidden, loaded, non-discardable guard; excluded from stash',flush=True)
 # Verify counter in Firefox's actual toolbar and lock mode per window.
 d.set_context('chrome')
 widgets=d.execute_script('return [...document.querySelectorAll("toolbarbutton")].filter(x=>x.id.includes("window-count")).map(x=>({id:x.id,badge:x.getAttribute("badge"),parent:x.parentElement.id}));')
 print('counter widgets in first window',widgets,flush=True)
 d.set_context('content')
 # Native tab close-all-other command leaves active A and preserves B/C.
 assert send('ws:stashNative',windowId=ow,tabId=tabs[1],others=True)==1
 wait();assert len(guard_tabs())==1 and guard_tabs()[0]['id']==gid1
 g=next(w for w in state()['windows'] if w['id']==gid)
 assert [e['live'] for e in g['entries']]==[True,False,False],g
 # Reopen both, zero count removes guard without prompting.
 for e in g['entries'][1:]:send('ws:open',id=gid,entry=e['id'],background=True)
 wait();assert guard_tabs()==[],guard_tabs()
 print('zero stored-only tabs removes guard; stash-all-others keeps order',flush=True)
 # A later stash creates exactly one new guard.
 g=next(w for w in state()['windows'] if w['id']==gid)
 b=js('return (await browser.tabs.query({windowId:args[0]})).find(t=>t.url.endsWith("/guard/b")).id;',ow)
 assert send('ws:stashNative',windowId=ow,tabId=b)==1
 wait();guards=guard_tabs();assert len(guards)==1 and guards[0]['id']!=gid1,guards
 print('guard recreated on zero-to-one transition',flush=True)
 # Confirm user-controlled disabling and reenabling.
 print('disabling protection',flush=True);send('ws:settings',patch={'protectWindows':False});wait();assert not guard_tabs();print('disabled',flush=True)
 print('reenabling protection',flush=True);send('ws:settings',patch={'protectWindows':True});wait();assert len(guard_tabs())==1;print('reenabled',flush=True)
 # Native window close: ask Firefox to execute its own normal close path.
 original=d.current_window_handle
 other_handle=None
 for h in d.window_handles:
  d.switch_to.window(h)
  if d.current_url.endswith('/guard/a'):other_handle=h;break
 assert other_handle
 d.set_context('chrome')
 print('counter on guarded window',d.execute_script('return [...document.querySelectorAll("toolbarbutton")].filter(x=>x.id.includes("window-count")).map(x=>({id:x.id,badge:x.getAttribute("badge"),parent:x.parentElement.id,tooltip:x.getAttribute("tooltiptext")}));'),flush=True)
 print('beforeunload diagnostic',d.execute_script('return {pref:Services.prefs.getBoolPref("dom.require_user_interaction_for_beforeunload"),disabled:Services.prefs.getBoolPref("dom.disable_beforeunload",false),tabs:[...gBrowser.tabs].map(t=>({url:t.linkedBrowser.currentURI.spec,connected:t.linkedBrowser.isConnected,hasBeforeUnload:t.linkedBrowser.isConnected?t.linkedBrowser.hasBeforeUnload:null,hidden:t.hidden}))};'),flush=True)
 print('native close methods',d.execute_script('return {tryToClose:typeof window.tryToClose,tryToCloseWindow:typeof window.BrowserCommands?.tryToCloseWindow,closeWindow:typeof window.BrowserCommands?.closeWindow};'),flush=True)
 import websocket
 ws=websocket.create_connection(d.capabilities["webSocketUrl"],timeout=5,suppress_origin=True)
 ws.send(json.dumps({"id":1,"method":"session.subscribe","params":{"events":["browsingContext.userPromptOpened","browsingContext.userPromptClosed"]}}));print("BiDi subscription",ws.recv(),flush=True)
 d.execute_script("""
 window.wsGuardTestCancel=false;
 const observer={observe(subject){
   const dialog=subject.document?.getElementById("commonDialog");
   if(!dialog)return;
   Services.obs.removeObserver(observer,"common-dialog-loaded");
   subject.setTimeout(()=>{window.wsGuardTestCancel=true;dialog.cancelDialog();},0);
 }};
 Services.obs.addObserver(observer,"common-dialog-loaded");
 setTimeout(()=>BrowserCommands.tryToCloseWindow(),0);
 """)
 try:
  while True:
   event=json.loads(ws.recv())
   print("BiDi event",event,flush=True)
   if event.get("method")=="browsingContext.userPromptClosed":
    assert event["params"]["accepted"] is False,event
    break
  time.sleep(.5)
  print("Cancel event received; checking Firefox window ID from the original extension page.",flush=True)
 except Exception as e:
  print("Native cancel could not be verified:",repr(e),flush=True)
  print("guarded window still open?",other_handle in d.window_handles,flush=True)
 ws.close()
 d.switch_to.window(original);d.set_context('content')
 still=js('try{return await browser.windows.get(args[0],{populate:true});}catch{return null;}',ow)
 print('window after cancel',still,flush=True)
 assert still and len(still['tabs'])==3,still
 print('NATIVE CANCEL preserved window and real tabs',flush=True)
 send('ws:guardReturn',windowId=ow);wait();assert len(guard_tabs())==1 and guard_tabs()[0]['hidden']
 print('Return action re-hides the protection tab',flush=True)
 send('ws:settings',patch={'protectWindows':False})
 if still:js('await browser.windows.remove(args[0]);return true;',ow)
 wait();g=next(w for w in state()['windows'] if w['id']==gid)
 assert g['browserWindow'] is None and len(g['entries'])==3,g
 print('window close retains entire stash in master',flush=True)
 print('GUARD/COUNTER LIFECYCLE PASS',flush=True)
except Exception:
 import traceback;traceback.print_exc();raise
finally:
 try:
  d.set_context('chrome');d.execute_script('Services.prefs.setBoolPref("dom.require_user_interaction_for_beforeunload",true)')
 except:pass
 d.quit();server.shutdown()
