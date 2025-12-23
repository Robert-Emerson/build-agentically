import { test, expect } from '@playwright/test';

test.describe('Documents', () => {
	// Create a project before each test
	test.beforeEach(async ({ page }) => {
		await page.goto('/projects', { waitUntil: 'networkidle' });
		await expect(page.getByRole('heading', { name: 'Projects' })).toBeVisible();

		// Create a test project
		await page.getByRole('button', { name: 'New Project' }).click();
		await expect(page.getByText('Create New Project')).toBeVisible();
		const projectName = `Doc Test Project ${Date.now()}`;
		await page.getByLabel('Project Name').fill(projectName);
		await page.getByRole('button', { name: 'Create Project' }).click();

		// Wait for modal to close and project to appear, then click it
		await expect(page.getByText('Create New Project')).not.toBeVisible();
		await page.getByText(projectName).click();

		// Wait for project workspace to load
		await expect(page.getByRole('button', { name: '+ New Document' })).toBeVisible();
	});

	test('can create a new document', async ({ page }) => {
		// Click "New Document" button
		await page.getByRole('button', { name: '+ New Document' }).click();

		// Verify modal is open
		await expect(page.getByText('Create New Document')).toBeVisible();

		// Fill in document title
		const docTitle = `Test Document ${Date.now()}`;
		await page.getByLabel('Document Title').fill(docTitle);

		// Tab to Cancel button
		await page.keyboard.press('Tab');
		await expect(page.getByRole('button', { name: 'Cancel' })).toBeFocused();

		// Tab to Create button
		await page.keyboard.press('Tab');
		await expect(page.getByRole('button', { name: 'Create', exact: true })).toBeFocused();

		// Click create
		await page.getByRole('button', { name: 'Create', exact: true }).click();

		// Verify modal closes and document appears in sidebar
		await expect(page.getByText('Create New Document')).not.toBeVisible();
		await expect(page.locator('aside').getByText(docTitle)).toBeVisible();
	});

	test('can cancel document creation with Escape key', async ({ page }) => {
		// Open modal
		await page.getByRole('button', { name: '+ New Document' }).click();
		await expect(page.getByText('Create New Document')).toBeVisible();

		// Click inside the modal to ensure focus is within it, then press Escape
		await page.getByLabel('Document Title').click();
		await page.keyboard.press('Escape');

		// Verify modal is closed
		await expect(page.getByText('Create New Document')).not.toBeVisible();
	});

	test('can create document by pressing Enter', async ({ page }) => {
		await page.getByRole('button', { name: '+ New Document' }).click();
		await expect(page.getByText('Create New Document')).toBeVisible();

		const docTitle = `Enter Test ${Date.now()}`;
		await page.getByLabel('Document Title').fill(docTitle);

		// Press Enter to submit
		await page.keyboard.press('Enter');

		// Verify document was created
		await expect(page.getByText('Create New Document')).not.toBeVisible();
		await expect(page.locator('aside').getByText(docTitle)).toBeVisible();
	});

	test('create button is disabled when title is empty', async ({ page }) => {
		await page.getByRole('button', { name: '+ New Document' }).click();
		await expect(page.getByText('Create New Document')).toBeVisible();

		// Create button should be disabled initially
		await expect(page.getByRole('button', { name: 'Create', exact: true })).toBeDisabled();

		// Type something
		await page.getByLabel('Document Title').fill('Test');
		await expect(page.getByRole('button', { name: 'Create', exact: true })).toBeEnabled();

		// Clear it
		await page.getByLabel('Document Title').fill('');
		await expect(page.getByRole('button', { name: 'Create', exact: true })).toBeDisabled();
	});

	test('can toggle between edit and preview modes', async ({ page }) => {
		// Create a document first
		await page.getByRole('button', { name: '+ New Document' }).click();
		await page.getByLabel('Document Title').fill('Toggle Test');
		await page.getByRole('button', { name: 'Create', exact: true }).click();

		// Should start in edit mode
		await expect(page.getByRole('button', { name: 'Edit' })).toHaveClass(/bg-blue-500/);

		// Click Preview
		await page.getByRole('button', { name: 'Preview' }).click();
		await expect(page.getByRole('button', { name: 'Preview' })).toHaveClass(/bg-blue-500/);

		// Click Edit to go back
		await page.getByRole('button', { name: 'Edit' }).click();
		await expect(page.getByRole('button', { name: 'Edit' })).toHaveClass(/bg-blue-500/);
	});
});
