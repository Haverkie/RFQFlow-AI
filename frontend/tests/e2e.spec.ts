import { test, expect } from '@playwright/test';

test.describe('RFQFlow AI Critical Workflows', () => {
  test('Login screen loads and displays demo credentials', async ({ page }) => {
    await page.goto('/login');
    await expect(page.locator('h2')).toContainText('RFQFlow AI');
    await expect(page.getByText('Admin Role')).toBeVisible();
    await expect(page.getByText('Sales Engineer')).toBeVisible();
  });

  test('Sign in as Admin and navigate dashboard', async ({ page }) => {
    await page.goto('/login');
    await page.getByRole('button', { name: 'Admin Role' }).click();
    await page.getByRole('button', { name: 'Sign In to Workspace' }).click();

    await expect(page).toHaveURL('/dashboard');
    await expect(page.getByText('Operations Executive Dashboard')).toBeVisible();
    await expect(page.getByText('Total RFQs Ingested')).toBeVisible();
  });

  test('Catalogue displays seeded industrial products', async ({ page }) => {
    await page.goto('/login');
    await page.getByRole('button', { name: 'Admin Role' }).click();
    await page.getByRole('button', { name: 'Sign In to Workspace' }).click();
    await expect(page).toHaveURL('/dashboard');

    await page.getByRole('link', { name: 'Product Catalogue' }).click();
    await expect(page).toHaveURL('/products');
    await expect(page.getByRole('heading', { name: 'Verified Product Catalogue' })).toBeVisible();
    await expect(page.getByText('CYL-PNE-50-100-DA')).toBeVisible();
  });
});
