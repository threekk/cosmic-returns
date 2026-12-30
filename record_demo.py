import pathlib,time,tempfile,subprocess,os
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as tmp:
 d=pathlib.Path(tmp)
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/tmp/chromium',headless=True,args=['--no-sandbox'])
  page=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
  page.goto((root/'index.html').as_uri())
  # Actual user interactions; this records the live app, not composited mockups.
  page.get_by_role('button',name='内耗',exact=True).click()
  page.locator('#note').fill('把反复责怪自己的瞬间，留在今年。')
  page.locator('#send').scroll_into_view_if_needed()
  frames=0
  def record(seconds):
   global frames
   n=round(seconds*15);start=time.monotonic()
   for j in range(n):
    target=start+j/15
    time.sleep(max(0,target-time.monotonic()))
    page.screenshot(path=str(d/f'{frames:04}.jpg'),type='jpeg',quality=88,animations='allow')
    frames+=1
  record(1.2); print('intro captured')
  page.locator('#send').click()
  record(4.7); print('motion captured')
  assert not page.locator('#receipt-wrap').is_hidden()
  b.close()
 subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','15','-i',str(d/'%04d.jpg'),'-vf','scale=780:1688:flags=lanczos','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart','-crf','21',str(root/'Cosmic_Returns_Animated_Demo.mp4')],check=True)
 print('Recorded',frames,'frames at 15 fps')
