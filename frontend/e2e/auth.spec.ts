import { test, expect } from '@playwright/test'

test('login page renders and accepts credentials', async ({ page }) => {
  await page.goto('/login')
  await expect(page.getByText('Sign in to your account')).toBeVisible()
  await page.getByLabel('Email address').fill('admin@fashionflow.local')
  await page.getByLabel('Password').fill('Admin@123')
  await page.getByRole('button', { name: 'Sign In' }).click()
  await expect(page.getByText('Business Overview')).toBeVisible({ timeout: 10000 })
})
