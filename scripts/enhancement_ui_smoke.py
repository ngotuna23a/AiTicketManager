"""Mock-only enhancement smoke; requires an EMPTY isolated DB and explicit URLs."""
import json
import os
import subprocess
import time
import urllib.request

import httpx

from ui_smoke import ARTIFACTS, API_URL, Browser, FRONTEND_URL, ROOT


def main():
    assert os.getenv('SMOKE_API_URL') and os.getenv('SMOKE_FRONTEND_URL'), 'Set explicit isolated smoke URLs.'
    with httpx.Client(base_url=API_URL, timeout=10) as api:
        assert api.get('/openapi.json').json()['x-ai-mode']=='MOCK', 'Never test a live provider.'
        assert api.get('/dashboard/stats').json()['total']==0, 'Use an EMPTY isolated mock database.'
        owned=[];browser=None;process=None;checks=[]
        try:
            for i in range(12):
                title=f'Synthetic browse invoice {i:02}' if i<6 else f'Synthetic browse bug {i:02}'
                r=api.post('/tickets',json={'title':title,'description':'Synthetic only. '+('Literal 100%_ fixture.' if i==0 else 'Search and pagination fixture.')})
                r.raise_for_status();id=r.json()['id'];owned.append(id)
                r=api.patch(f'/tickets/{id}',json={'category':'BILLING' if i<6 else 'TECHNICAL','priority':'HIGH' if i<3 else 'LOW' if i>=9 else 'MEDIUM','status':['OPEN','IN_PROGRESS','RESOLVED'][i%3]})
                r.raise_for_status()
            process=subprocess.Popen([
                'C:/Program Files/Google/Chrome/Application/chrome.exe','--headless=new','--disable-gpu','--no-first-run',
                '--remote-debugging-port=9225','--user-data-dir='+str(ROOT/'artifacts/enhancement-smoke-profile'),'about:blank',
            ],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
            for _ in range(100):
                try:
                    with urllib.request.urlopen('http://127.0.0.1:9225/json',timeout=1) as response:pages=json.load(response)
                    break
                except OSError:time.sleep(.1)
            browser=Browser(next(p['webSocketDebuggerUrl'] for p in pages if p['type']=='page'))
            browser.navigate('/tickets',"document.querySelectorAll('tbody tr').length === 10 && document.body.innerText.includes('12 matching tickets')")
            assert browser.js("document.querySelector('[aria-label=Pagination]').innerText.includes('Page 1 of 2')")
            browser.screenshot('module-tickets.png')
            browser.click('Next →')
            browser.wait("new URLSearchParams(location.search).get('page') === '2' && document.querySelectorAll('tbody tr').length === 2")
            browser.select('[name=sort]','priority');browser.click('Apply filters')
            browser.wait("document.querySelectorAll('tbody tr').length === 10 && new URLSearchParams(location.search).get('sort') === 'priority'")
            assert browser.js("Array.from(document.querySelectorAll('tbody tr')).slice(0,3).every(r=>r.cells[2].innerText==='High')")
            checks.append('server pagination, page reset and highest-priority sorting')

            browser.navigate('/tickets?page_size=3',"document.querySelectorAll('tbody tr').length===3")
            assert browser.js("document.querySelector('[name=page_size]').value==='3'")
            browser.select('[name=page_size]','10');browser.click('Apply filters')
            browser.wait("document.querySelectorAll('tbody tr').length===10")
            checks.append('valid custom URL page size matches dropdown and server page')

            browser.fill('[name=q]','100%_')
            browser.select('[name=category]','BILLING');browser.select('[name=status]','OPEN');browser.select('[name=priority]','HIGH')
            browser.click('Apply filters')
            browser.wait("document.querySelectorAll('tbody tr').length===1 && document.body.innerText.includes('1 matching ticket')")
            assert browser.js("document.querySelector('[name=q]').value==='100%_' && document.querySelector('[name=category]').value==='BILLING'")
            checks.append('literal search with combined filters and URL state')
            browser.navigate('/tickets?page=100',"document.body.innerText.includes('No tickets match')")
            browser.click('First page')
            browser.wait("document.querySelectorAll('tbody tr').length===10")
            checks.append('out-of-range empty state and first-page recovery')

            browser.navigate('/',"document.querySelector('[data-testid=resolution-rate]')?.textContent==='33.3%'")
            assert browser.js("document.querySelector('[data-testid=high-priority-count]').textContent==='3' && document.querySelectorAll('.status-chart progress').length===3")
            browser.screenshot('module-dashboard.png')
            checks.append('database-derived resolution rate, high-priority KPI and status bars')
            browser.command('Emulation.setDeviceMetricsOverride',{'width':390,'height':844,'deviceScaleFactor':1,'mobile':True})
            assert browser.js('document.documentElement.scrollWidth <= 390')
            browser.screenshot('module-dashboard-mobile.png')
            browser.navigate('/tickets',"document.querySelectorAll('tbody tr').length===10")
            assert browser.js('document.documentElement.scrollWidth <= 390')
            browser.screenshot('module-tickets-mobile.png')
            checks.append('mobile dashboard/list without page overflow')
            browser.command('Emulation.setDeviceMetricsOverride',{'width':1280,'height':900,'deviceScaleFactor':1,'mobile':False})

            browser.click('+ Create ticket')
            browser.fill('#title','Synthetic polish UI create')
            browser.fill('#description','Synthetic only. Verify fixed success notifications across navigation.')
            browser.click('Create ticket')
            browser.wait("document.querySelector('h1')?.textContent==='Synthetic polish UI create' && document.querySelector('.toast')?.textContent.includes('Ticket created.')")
            created_id=int(browser.js('location.pathname.split("/").pop()'));owned.append(created_id)
            browser.wait("Array.from(document.querySelectorAll('button')).some(e=>e.textContent==='Delete' && !e.disabled)")
            browser.dialog_choice=True;browser.click('Delete')
            browser.wait("location.pathname==='/tickets' && document.querySelector('.toast')?.textContent.includes('Ticket deleted.')")
            browser.js("document.querySelector('[aria-label=\"Dismiss notification\"]').click()")
            assert browser.js("!document.querySelector('.toast')")
            checks.append('create/delete flash toasts and keyboard-labelled dismiss')

            browser.navigate(f'/tickets/{owned[0]}',"document.body.innerText.includes('Backend mode: Mock/Demo')")
            browser.js("window.originalSmokeFetch=window.fetch; window.fetch=(input, options)=>String(input).endsWith('/classify') ? Promise.resolve(new Response(JSON.stringify({error:{code:'UNAVAILABLE',message:'Synthetic provider failure.'}}),{status:503,headers:{'Content-Type':'application/json'}})) : window.originalSmokeFetch(input,options)")
            browser.click('Classify ticket')
            browser.wait("document.querySelector('[role=alert]')?.textContent.includes('Synthetic provider failure.')")
            browser.click('Edit')
            browser.wait("!!document.querySelector('#description')")
            assert browser.js("!document.querySelector('[role=alert]')")
            browser.fill('#description','Synthetic updated after a simulated provider failure.')
            browser.click('Save changes')
            browser.wait("document.querySelector('.toast')?.textContent.includes('Ticket updated.')")
            assert browser.js("!document.querySelector('[role=alert]') && document.body.innerText.includes('Synthetic updated after a simulated provider failure.')")
            browser.js('window.fetch=window.originalSmokeFetch')
            checks.append('successful human edit clears stale AI error and success state')

            api.patch(f'/tickets/{owned[11]}',json={'title':'Synthetic browse <img src=x onerror="window.ticketInjectionExecuted=true">'}).raise_for_status()
            browser.navigate(f'/tickets/{owned[11]}',"document.querySelector('h1')?.textContent.includes('<img') && document.body.innerText.includes('Backend mode: Mock/Demo')")
            browser.click('Classify ticket')
            browser.wait("document.querySelector('.toast')?.textContent.includes('Classification saved.')")
            assert browser.js("!document.querySelector('img') && !window.ticketInjectionExecuted")
            checks.append('untrusted Ticket/mock summary render as text, not executable HTML')
            api.delete(f'/tickets/{owned[11]}').raise_for_status()
            browser.click('Classify ticket')
            browser.wait("document.querySelector('[role=alert]')?.textContent.includes('Ticket not found')")
            browser.click('Reload')
            browser.wait("document.querySelector('[role=alert]')?.textContent.includes('Ticket not found') && !document.querySelector('h1')")
            assert browser.js("!Array.from(document.querySelectorAll('button')).some(e=>['Edit','Delete','Classify ticket'].includes(e.textContent))")
            checks.append('deleted-Ticket reload clears stale details and mutation controls')

            browser.navigate('/',"document.querySelector('.metric strong')?.textContent==='11'")
            assert browser.js("document.querySelector('[data-testid=resolution-rate]').textContent==='27.3%'")
            checks.append('dashboard refreshes after create/delete without hardcoded counts')
            assert not browser.errors,browser.errors
            report={'status':'PASS','checks':checks,'javascript_exceptions':browser.errors,'mode':'MOCK','live_api_calls':0,'frontend_url':FRONTEND_URL,'api_url':API_URL}
            (ARTIFACTS/'enhancement-ui-smoke.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(json.dumps(report,indent=2))
        finally:
            if browser:browser.connection.__exit__(None,None,None)
            if process:process.terminate();process.wait(timeout=10)
            for id in owned:
                result=api.delete(f'/tickets/{id}')
                assert result.status_code in (204,404)


if __name__=='__main__':main()
