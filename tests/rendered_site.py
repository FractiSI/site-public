#!/usr/bin/env python3
"""Real Chrome rendered QA using the W3C WebDriver protocol and Python stdlib.

Run from the repository with Chrome + chromedriver installed. No downloads,
credentials or third-party Python packages are used. Serves only local files.
"""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import base64, functools, json, os, shutil, subprocess, threading, time
from urllib.request import Request, urlopen
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "qa-screenshots"
BASE = "http://127.0.0.1:9515"
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

def request(method, path, data=None):
    payload = None if data is None else json.dumps(data).encode()
    try:
        with urlopen(Request(BASE+path, data=payload, method=method,
                            headers={"Content-Type": "application/json"}), timeout=20) as r:
            return json.loads(r.read())["value"]
    except HTTPError as e:
        raise RuntimeError(f"WebDriver {method} {path}: {e.read().decode()[:500]}") from e

def wait_driver():
    for _ in range(60):
        try:
            if request("GET", "/status").get("ready"): return
        except OSError:
            pass
        time.sleep(.25)
    raise RuntimeError("ChromeDriver not ready")

def session(js_enabled=True):
    options={"args":["--headless=new","--disable-dev-shm-usage","--no-sandbox"],
             "prefs":{"profile.default_content_setting_values.javascript":1 if js_enabled else 2}}
    return request("POST","/session",{"capabilities":{"alwaysMatch":{"browserName":"chrome","goog:chromeOptions":options}}})["sessionId"]

def wd(s, method, path, data=None):
    return request(method, "/session/"+s+path, data)

def script(s, source, *args):
    return wd(s,"POST","/execute/sync",{"script":source,"args":list(args)})

def element(s, selector):
    return wd(s,"POST","/element",{"using":"css selector","value":selector})["element-6066-11e4-a52e-4f735466cecf"]

def start_url(s, site, path):
    wd(s,"POST","/url",{"url":site+path})
    assert script(s,"return document.readyState") in ("interactive","complete")

def screenshot(s,name):
    (OUT/name).write_bytes(base64.b64decode(wd(s,"GET","/screenshot")))

def check_layout(s, site, width):
    wd(s,"POST","/goog/cdp/execute",{"cmd":"Emulation.setDeviceMetricsOverride","params":{"width":width,"height":900,"deviceScaleFactor":1,"mobile":False}})
    for path in ("/","/fractiai.html"):
        start_url(s,site,path)
        dimensions=script(s,"return [innerWidth,document.documentElement.scrollWidth,document.querySelectorAll('h1').length]")
        assert dimensions[0]==width,(path,width,dimensions)
        assert dimensions[1]<=width+1,(path,width,dimensions)
        assert dimensions[2]==1,(path,width,"heading count")
        screenshot(s,f"{'home' if path=='/' else 'history'}-{width}.png")
        # Genuine keyboard Tab should land on the visible-on-focus skip link.
        wd(s,"POST","/actions",{"actions":[{"type":"key","id":"keyboard","actions":[{"type":"keyDown","value":"\ue004"},{"type":"keyUp","value":"\ue004"}]}]})
        assert script(s,"return document.activeElement.classList.contains('skip')"), (path,width,"skip link is not first tab stop")
        if path.endswith(".html"):
            assert script(s,"return document.querySelectorAll('.repo-list li:not([hidden])').length")==100
            # Exercise actual DOM event listeners, including real reset click.
            script(s,"const e=document.querySelector('#query'); e.value='frontier-world-model'; e.dispatchEvent(new Event('input',{bubbles:true}));")
            assert 0<script(s,"return document.querySelectorAll('.repo-list li:not([hidden])').length")<100
            script(s,"const e=document.querySelector('#query'); e.value='nonexistentzzzz'; e.dispatchEvent(new Event('input',{bubbles:true}));")
            assert script(s,"return document.querySelectorAll('.repo-list li:not([hidden])').length")==0
            assert script(s,"return document.querySelector('#status').textContent.includes('No matching')")
            wd(s,"POST",f"/element/{element(s,'#clear')}/click",{})
            assert script(s,"return document.querySelectorAll('.repo-list li:not([hidden])').length")==100
            assert script(s,"return document.activeElement.id==='query'")
            script(s,"const e=document.querySelector('#category'); e.value='Frontier world models'; e.dispatchEvent(new Event('change',{bubbles:true}));")
            assert 0<script(s,"return document.querySelectorAll('.repo-list li:not([hidden])').length")<100
        print(f"PASS viewport={width} path={path}: no horizontal overflow, heading, keyboard; archive filters where applicable")

def main():
    OUT.mkdir(exist_ok=True)
    driver=shutil.which("chromedriver") or str(Path(os.environ.get("CHROMEWEBDRIVER","/usr/local/share/chromedriver-linux64"))/"chromedriver")
    if not Path(driver).is_file():
        raise RuntimeError("ChromeDriver not installed")
    httpd=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(QuietHandler,directory=str(ROOT)))
    worker=threading.Thread(target=httpd.serve_forever,daemon=True); worker.start()
    site=f"http://127.0.0.1:{httpd.server_port}"
    proc=subprocess.Popen([driver,"--port=9515","--allowed-ips=127.0.0.1"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    s=None
    try:
        wait_driver()
        s=session()
        for width in (320,768,1440): check_layout(s,site,width)
        wd(s,"DELETE",""); s=None
        s=session(js_enabled=False)
        wd(s,"POST","/url",{"url":site+"/fractiai.html"})
        items=wd(s,"POST","/elements",{"using":"css selector","value":".repo-list li"})
        assert len(items)==100,"No-JS catalog must contain all entries"
        assert wd(s,"GET",f"/element/{element(s,'.repo-list li')}/displayed")
        assert not wd(s,"GET",f"/element/{element(s,'.filter')}/displayed")
        print("PASS JavaScript disabled: entire catalog present and unavailable controls hidden")
    finally:
        if s:
            try: wd(s,"DELETE","")
            except Exception: pass
        proc.terminate(); proc.wait(timeout=10); httpd.shutdown()

if __name__=="__main__":
    main()
