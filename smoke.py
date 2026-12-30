import os, pathlib, re, tempfile
from playwright.sync_api import sync_playwright
from PIL import Image
root=pathlib.Path(__file__).parent
with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH","/tmp/chromium"),headless=True,args=["--no-sandbox","--disable-dev-shm-usage"])
  page=browser.new_page(viewport={"width":1440,"height":1000},accept_downloads=True,reduced_motion="reduce")
  errors=[];http=[];page.on("pageerror",lambda error:errors.append(str(error)));page.on("request",lambda req:http.append(req.url) if req.url.startswith(("http:","https:")) else None)
  page.goto((root/"index.html").as_uri())
  page.screenshot(path=str(root/"desktop-preview.png"),full_page=True)
  page.get_by_role("button",name="遗憾",exact=True).click()
  page.locator("#note").fill("PRIVATE_DO_NOT_EXPORT_89")
  assert page.locator("#count").inner_text()=="24" or page.locator("#count").inner_text()==str(len("PRIVATE_DO_NOT_EXPORT_89"))
  page.locator("#send").click()
  assert page.locator("#note").input_value()==""
  assert page.locator("#send").is_disabled()
  page.locator("#receipt-wrap").wait_for(state="visible")
  assert "PRIVATE_DO_NOT_EXPORT_89" not in page.locator("#receipt").inner_text()
  assert page.locator("#fortune").inner_text() in ["遗憾也可以只是一段故事。","别让过去占满新的日子。","愿你轻装上路。"]
  page.screenshot(path=str(root/"result-preview.png"),full_page=True)
  with page.expect_download() as d: page.locator("#save").click()
  d.value.save_as(str(root/"example-receipt.png"))
  im=Image.open(root/"example-receipt.png");assert im.size==(900,1200) and im.format=="PNG"
  assert "PRIVATE_DO_NOT_EXPORT_89" not in (root/"example-receipt.png").read_bytes().decode("latin-1")
  page.locator("#again").click()
  assert page.locator("#note").input_value()=="" and page.locator("#send").is_enabled()
  assert page.locator("#receipt-wrap").is_hidden()
  page.locator("#send").click();page.locator("#receipt-wrap").wait_for(state="visible")
  assert not errors and not http,(errors,http)
  mobile=browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True,reduced_motion="reduce")
  mobile.goto((root/"index.html").as_uri());assert mobile.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
  mobile.screenshot(path=str(root/"mobile-preview.png"),full_page=True)
  mobile.locator("#note").fill("明天开始新的生活")
  mobile.locator("#send").click();mobile.locator("#receipt-wrap").wait_for(state="visible");assert mobile.locator("#note").input_value()==""
  mobile.screenshot(path=str(root/"mobile-result.png"),full_page=True)
  browser.close()
print("PASS: desktop and 390px mobile, category selection, private note erased, reduced motion, receipt generation and 900x1200 PNG saving, no network, repeat/reset and no horizontal overflow")
