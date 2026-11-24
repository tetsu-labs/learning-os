const { test, expect } = require('@playwright/test');
test.beforeEach(async ({ page }) => {
  await page.goto('/index.html');
  await page.evaluate(() => localStorage.clear());
  await page.reload();
});
test('add, search, toggle, delete and persistence', async ({ page }) => {
  await page.locator('#title').fill('CCNA');
  await page.getByRole('button', { name: '追加' }).click();
  await expect(page.locator('#tasks li')).toHaveCount(1);
  await page.reload();
  await expect(page.locator('#tasks li')).toHaveCount(1);
  await page.locator('#title').fill('AWS');
  await page.getByRole('button', { name: '追加' }).click();
  await page.locator('#search').fill('CCNA');
  await expect(page.locator('#tasks li')).toHaveCount(1);
  await page.locator('#tasks input[type=checkbox]').check();
  await page.locator('#filter').selectOption('open');
  await expect(page.locator('#tasks li')).toHaveCount(0);
  await page.locator('#filter').selectOption('all');
  await page.locator('#tasks button').filter({ hasText: '削除' }).click();
  await expect(page.locator('#count')).toContainText('全 1 件');
});
test('edit title', async ({ page }) => {
  await page.locator('#title').fill('before');
  await page.getByRole('button', { name: '追加' }).click();
  page.once('dialog', d => d.accept('after'));
  await page.getByRole('button', { name: '編集' }).click();
  await expect(page.locator('#tasks')).toContainText('after');
});
test('safe text rendering', async ({ page }) => {
  await page.locator('#title').fill('<img src=x onerror=alert(1)>');
  await page.getByRole('button', { name: '追加' }).click();
  await expect(page.locator('#tasks img')).toHaveCount(0);
  await expect(page.locator('#tasks')).toContainText('<img src=x onerror=alert(1)>');
});
test('API success', async ({ page }) => {
  await page.route('https://jsonplaceholder.typicode.com/**', r => r.fulfill({
    status: 200, contentType: 'application/json',
    body: JSON.stringify([{ title: 'API Task', completed: false }])
  }));
  await page.locator('#load').click();
  await expect(page.locator('#tasks')).toContainText('API Task');
  await expect(page.locator('#status')).toContainText('1 件読み込みました');
});
test('API HTTP failure recovers button', async ({ page }) => {
  await page.route('https://jsonplaceholder.typicode.com/**', r => r.fulfill({ status: 503, body: 'unavailable' }));
  await page.locator('#load').click();
  await expect(page.locator('#status')).toContainText('HTTP 503');
  await expect(page.locator('#load')).toBeEnabled();
});
test('corrupted storage does not crash', async ({ page }) => {
  await page.evaluate(() => localStorage.setItem('javascript-learning-todos-v1', '{invalid'));
  await page.reload();
  await expect(page.locator('#count')).toContainText('全 0 件');
});
