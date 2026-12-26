// The link previews of the main trackers page, one per year: only that year's calendar (Ben asked, in place of a picture of the whole page).
// Serve the site on port 8000, then: node _tools/og_calendar.js (needs Playwright). Remake 2026's when its calendar has changed a lot.
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),c=await b.newContext({viewport:{width:1200,height:800}});
await Promise.all([2026,2025,2024,2023].map(async y=>{const g=await c.newPage();await g.goto('http://localhost:8000/trackers/'+y+'/');
await g.evaluate(()=>{const d=document.createElement('div');d.className='ogc';document.querySelectorAll('.cals>div:first-child>.cm,.cals>div:first-child>.cal').forEach(e=>d.append(e));document.body.replaceChildren(d)});
await g.addStyleTag({content:'body{margin:0;height:800px;display:flex;align-items:center;justify-content:center;background:#fafafa}.ogc{width:1080px}.ogc .cm{font-size:19px!important;margin-bottom:12px!important;gap:4px!important}.ogc .cal{gap:4px!important}.ogc .cal+.cm{margin-top:30px!important}'});
await g.waitForTimeout(600);await g.screenshot({path:__dirname+'/../images/og-calendar-'+y+'.jpg',type:'jpeg',quality:90})}));await b.close()})();
