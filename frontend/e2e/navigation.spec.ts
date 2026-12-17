import { test, expect } from '@playwright/test'

test('register link navigates to customer registration', async ({ page }) => {
  await page.goto('/login')
  await page.getByRole('link', { name: 'Create an account' }).click()
  await expect(page.getByText('Create Customer Account')).toBeVisible()
})
