// 处理腾讯文档表格的脚本
// 该脚本会读取C列和G列的URL，打开并截图

const puppeteer = require('puppeteer');
const fs = require('fs');
const path = require('path');

async function processSheet() {
  const browser = await puppeteer.launch({
    headless: false,
    defaultViewport: { width: 1920, height: 1080 }
  });

  const page = await browser.newPage();
  
  // 打开腾讯文档
  const sheetUrl = 'https://doc.weixin.qq.com/sheet/e3_AT8AwwaIADECNApuPx6hySRO3Hore?scode=AJEAIQdfAAoMhCKCK0AT8AwwaIADE&newPad=1&newPadType=clone&tab';
  await page.goto(sheetUrl, { waitUntil: 'networkidle2', timeout: 60000 });
  
  // 等待表格加载
  await page.waitForTimeout(5000);
  
  // 尝试通过JavaScript获取表格数据
  const tableData = await page.evaluate(() => {
    // 尝试多种方式获取数据
    const methods = [
      () => {
        if (window.SpreadsheetApp) {
          return { method: 'SpreadsheetApp', keys: Object.keys(window.SpreadsheetApp) };
        }
      },
      () => {
        // 查找所有可能包含URL的元素
        const cells = document.querySelectorAll('div[data-col], span[data-col]');
        const data = [];
        cells.forEach(cell => {
          const col = cell.getAttribute('data-col');
          const row = cell.getAttribute('data-row');
          const text = cell.innerText || cell.textContent;
          if (text && text.trim()) {
            data.push({ col, row, text: text.trim() });
          }
        });
        return { method: 'dom-scan', data };
      },
      () => {
        // 尝试获取所有链接
        const links = document.querySelectorAll('a[href]');
        const urls = [];
        links.forEach(link => {
          urls.push(link.href);
        });
        return { method: 'links', urls };
      }
    ];
    
    for (const method of methods) {
      try {
        const result = method();
        if (result && (result.data?.length > 0 || result.urls?.length > 0 || result.keys?.length > 0)) {
          return result;
        }
      } catch (e) {
        console.error('Method failed:', e);
      }
    }
    
    return { error: 'No data extraction method succeeded' };
  });
  
  console.log('Table data:', JSON.stringify(tableData, null, 2));
  
  // 截图保存当前页面
  await page.screenshot({ path: 'sheet_view.png', fullPage: true });
  
  await browser.close();
}

processSheet().catch(console.error);
