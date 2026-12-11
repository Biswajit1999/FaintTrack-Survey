'use strict';
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const http=require('node:http'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..');
const mime={'.html':'text/html','.js':'application/javascript','.css':'text/css','.svg':'image/svg+xml'};
async function run(){
  const server=http.createServer((req,res)=>{
    const url=new URL(req.url,'http://localhost');
    const file=path.resolve(root,'.'+(url.pathname==='/'?'/index.html':url.pathname));
    if(!file.startsWith(root+path.sep)||!fs.existsSync(file)||!fs.statSync(file).isFile()){res.writeHead(404);res.end();return;}
    res.writeHead(200,{'Content-Type':mime[path.extname(file)]||'application/octet-stream'});fs.createReadStream(file).pipe(res);
  });
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  let browser;
  try{
    browser=await chromium.launch({headless:true});
    for(const width of [1440,390]){
      const page=await browser.newPage({viewport:{width,height:900},acceptDownloads:true});
      const errors=[];page.on('pageerror',e=>errors.push(e.message));
      await page.goto('http://127.0.0.1:'+server.address().port+'/',{waitUntil:'load'});
      const isFaint=await page.locator('#motion').count()===1;
      const field=isFaint?'#trial-v':'#lambda';
      const metric=isFaint?'#drift-metric':'#airy';
      const before=await page.locator(metric).textContent();
      await page.locator(field).evaluate((el,value)=>{el.value=String(value);el.dispatchEvent(new Event('input',{bubbles:true}));},isFaint?0:800);
      const after=await page.locator(metric).textContent();
      assert.notEqual(before,after,'slider updates a physical quantity');
      assert.ok(!after.includes('n/a')&&!after.includes('—'),'finite readout');
      const animation=isFaint?'#motion-play':'#pulse-play';
      const visual=isFaint?'#epoch-img':'#lidar-canvas';
      const snapshot=await page.locator(visual).evaluate(c=>c.toDataURL());
      await page.locator(animation).click();
      await page.waitForFunction(({selector,initial})=>document.querySelector(selector).toDataURL()!==initial,{selector:visual,initial:snapshot},{timeout:3000});
      await page.locator(animation).click();
      assert.equal(await page.locator(animation).getAttribute('aria-pressed'),'false');
      await page.locator('#search').fill('no-such-evidence-999');
      assert.equal(await page.locator('#records tr:visible').count(),0);
      await page.locator('#search').fill('');
      assert.ok(await page.locator('#records tr:visible').count()>0);
      const downloadPromise=page.waitForEvent('download');
      await page.locator('#export').click();const download=await downloadPromise;
      assert.equal(download.suggestedFilename(),'scientific-evidence.csv');
      assert.equal(errors.length,0,errors.join('; '));
      const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+2);
      assert.equal(overflow,false,'page has no horizontal overflow at '+width);
      await page.screenshot({path:'website-'+width+'.png',fullPage:true,animations:'disabled'});
      console.log('Browser simulation, animation, filter, export and layout passed at '+width+'px');
      await page.close();
    }
  }finally{if(browser)await browser.close();await new Promise(resolve=>server.close(resolve));}
}
run().catch(e=>{console.error(e);process.exitCode=1;});
