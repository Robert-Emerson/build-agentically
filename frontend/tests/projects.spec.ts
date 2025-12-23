import { test, expect } from '@playwright/test';

test.describe('Projects', () => {
	test('can create a new project', async ({ page }) => {
		// Navigate to projects page and wait for full load
		await page.goto('/projects', { waitUntil: 'networkidle' });

		// Wait for page to be fully loaded and hydrated
		await expect(page.getByRole('heading', { name: 'Projects' })).toBeVisible();

		// Click "New Project" button
		await page.getByRole('button', { name: 'New Project' }).click();

		// Verify modal is open
		await expect(page.getByText('Create New Project')).toBeVisible();

		// Fill in project name
		const projectName = `Test Project ${Date.now()}`;
		await page.getByLabel('Project Name').fill(projectName);

		// Tab to description field
		await page.keyboard.press('Tab');
		await expect(page.getByLabel('Description (optional)')).toBeFocused();

		// Fill in description
		await page.getByLabel('Description (optional)').fill('A test project description');

		// Tab to Cancel button
		await page.keyboard.press('Tab');
		await expect(page.getByRole('button', { name: 'Cancel' })).toBeFocused();

		// Tab to Create button
		await page.keyboard.press('Tab');
		await expect(page.getByRole('button', { name: 'Create Project' })).toBeFocused();

		// Click create
		await page.getByRole('button', { name: 'Create Project' }).click();

		// Verify modal closes and project appears in list
		await expect(page.getByText('Create New Project')).not.toBeVisible();
		await expect(page.getByText(projectName)).toBeVisible();
	});

	test('can cancel project creation with Escape key', async ({ page }) => {
		await page.goto('/projects', { waitUntil: 'networkidle' });
		await expect(page.getByRole('heading', { name: 'Projects' })).toBeVisible();

		// Open modal
		await page.getByRole('button', { name: 'New Project' }).click();
		await expect(page.getByText('Create New Project')).toBeVisible();

		// Press Escape to close
		await page.keyboard.press('Escape');

		// Verify modal is closed
		await expect(page.getByText('Create New Project')).not.toBeVisible();
	});

	test('can delete a project', async ({ page }) => {
		await page.goto('/projects', { waitUntil: 'networkidle' });
		await expect(page.getByRole('heading', { name: 'Projects' })).toBeVisible();

		// Create a project first
		await page.getByRole('button', { name: 'New Project' }).click();
		await expect(page.getByText('Create New Project')).toBeVisible();
		const projectName = `Delete Me ${Date.now()}`;
		await page.getByLabel('Project Name').fill(projectName);
		await page.getByRole('button', { name: 'Create Project' }).click();

		// Wait for project to appear
		await expect(page.getByText(projectName)).toBeVisible();

		// Set up dialog handler for confirmation
		page.on('dialog', (dialog) => dialog.accept());

		// Find the project card and hover to reveal delete button
		const projectCard = page.locator('a', { hasText: projectName });
		await projectCard.hover();

		// Click delete
		await projectCard.getByRole('button', { name: 'Delete' }).click();

		// Verify project is removed
		await expect(page.getByText(projectName)).not.toBeVisible();
	});

	test('create button is disabled when name is empty', async ({ page }) => {
		await page.goto('/projects', { waitUntil: 'networkidle' });
		await expect(page.getByRole('heading', { name: 'Projects' })).toBeVisible();

		await page.getByRole('button', { name: 'New Project' }).click();
		await expect(page.getByText('Create New Project')).toBeVisible();

		// Create button should be disabled initially
		await expect(page.getByRole('button', { name: 'Create Project' })).toBeDisabled();

		// Type something
		await page.getByLabel('Project Name').fill('Test');
		await expect(page.getByRole('button', { name: 'Create Project' })).toBeEnabled();

		// Clear it
		await page.getByLabel('Project Name').fill('');
		await expect(page.getByRole('button', { name: 'Create Project' })).toBeDisabled();
	});
});
