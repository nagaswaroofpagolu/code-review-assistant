import {smoke,assert} from './harness.mjs';
process.env.PORTFOLIO_REACT='1';
await smoke({command:'python',args:['-m','uvicorn','app:app','--host','127.0.0.1','--port','8001'],base:'http://127.0.0.1:8001',ready:'/api/health',run:async page=>{
 await page.getByRole('heading',{name:'Review workspace'}).waitFor();
 await page.getByRole('button',{name:'Load demo project'}).click();
 await page.getByRole('button',{name:'Run project scan'}).click();
 await page.getByText('11 findings',{exact:true}).waitFor();
 await page.getByRole('button',{name:'Preview fix'}).click();
 await page.getByText('1 proposed edit(s). Check behavior before applying.').waitFor();
 await page.getByRole('button',{name:'Apply reviewed patch'}).click();
 assert.match(await page.getByLabel('Python source code').inputValue(),/value is None/);
 await page.getByRole('button',{name:'Review file'}).click();
 await page.getByText('Review complete.',{exact:true}).waitFor();
 assert.equal(await page.locator('.stat').filter({hasText:'Findings in selected file'}).locator('strong').innerText(),'6');
 await page.getByRole('tab',{name:'Similar examples'}).click();
 await page.getByText('Untrusted code execution',{exact:true}).waitFor();
}});
