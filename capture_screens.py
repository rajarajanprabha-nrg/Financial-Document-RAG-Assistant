"""Capture real Streamlit UI; run streamlit run app.py --server.port 8515 first."""
from pathlib import Path
from playwright.sync_api import sync_playwright
BASE=Path(__file__).resolve().parent; dest=BASE/'output'/'screenshots';dest.mkdir(exist_ok=True)
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':1440,'height':1060},device_scale_factor=1)
 page.goto('http://127.0.0.1:8515',wait_until='networkidle',timeout=60000)
 page.get_by_role('button',name='What was Q3 2025 revenue?',exact=True).wait_for(timeout=60000)
 page.get_by_role('button',name='What was Q3 2025 revenue?',exact=True).click()
 page.get_by_text('USD 320 million',exact=False).first.wait_for(timeout=60000);page.wait_for_timeout(800)
 page.screenshot(path=str(dest/'chat.png'))
 page.get_by_text('Citations and retrieval details',exact=False).first.scroll_into_view_if_needed();page.wait_for_timeout(400)
 page.screenshot(path=str(dest/'citations.png'))
 page.get_by_role('tab',name='Document browser').click();page.get_by_text('Extracted page text').wait_for();page.wait_for_timeout(700)
 page.screenshot(path=str(dest/'document_browser.png'))
 page.get_by_role('tab',name='Search analytics').click();page.get_by_text('Top unanswered questions',exact=False).wait_for();page.wait_for_timeout(1000)
 page.screenshot(path=str(dest/'analytics.png'))
 page.get_by_role('tab',name='Evaluation').click();page.get_by_text('Grounded accuracy',exact=True).wait_for();page.wait_for_timeout(600)
 page.screenshot(path=str(dest/'evaluation.png'))
 page.get_by_role('tab',name='Ask documents').click();page.get_by_role('button',name='What was FY 2030 revenue?',exact=True).click();page.get_by_text('I_DONT_KNOW',exact=False).first.wait_for(timeout=30000);page.wait_for_timeout(500)
 page.get_by_text('I_DONT_KNOW',exact=False).first.scroll_into_view_if_needed();page.screenshot(path=str(dest/'refusal.png'))
 print('PASS: chat, citations, original PDF, analytics, evaluation and refusal UI captured.')
 browser.close()
