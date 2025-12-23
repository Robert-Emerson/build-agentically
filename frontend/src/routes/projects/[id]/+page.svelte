<script lang="ts">
	import { onMount, onDestroy } from 'svelte';
	import { page } from '$app/stores';
	import { projectsApi } from '$lib/api/projects';
	import { documentsApi } from '$lib/api/documents';
	import type { Project } from '$lib/types/project';
	import type { Document } from '$lib/types/document';
	import DocumentEditor from '$lib/components/DocumentEditor.svelte';
	import MarkdownPreview from '$lib/components/MarkdownPreview.svelte';

	let project = $state<Project | null>(null);
	let documents = $state<Document[]>([]);
	let selectedDocument = $state<Document | null>(null);
	let isLoading = $state(true);
	let error = $state<string | null>(null);

	// Editor state
	let editorContent = $state('');
	let viewMode = $state<'edit' | 'preview'>('edit');
	let isSaving = $state(false);
	let lastSaved = $state<Date | null>(null);
	let hasUnsavedChanges = $state(false);

	// Create document modal
	let showCreateModal = $state(false);
	let newDocTitle = $state('');
	let isCreatingDoc = $state(false);

	// Debounce timer
	let saveTimeout: ReturnType<typeof setTimeout> | null = null;
	const SAVE_DELAY = 1500; // 1.5 seconds

	$effect(() => {
		const projectId = $page.params.id;
		if (projectId) {
			loadProject(projectId);
		}
	});

	onDestroy(() => {
		if (saveTimeout) clearTimeout(saveTimeout);
	});

	async function loadProject(projectId: string) {
		isLoading = true;
		error = null;
		try {
			const [projectData, docsData] = await Promise.all([
				projectsApi.get(projectId),
				documentsApi.list(projectId)
			]);
			project = projectData;
			documents = docsData;

			// Select first document if available
			if (docsData.length > 0) {
				selectDocument(docsData[0]);
			}
		} catch (e) {
			error = e instanceof Error ? e.message : 'Failed to load project';
		} finally {
			isLoading = false;
		}
	}

	function selectDocument(doc: Document) {
		// Save current document if there are unsaved changes
		if (hasUnsavedChanges && selectedDocument) {
			saveDocument();
		}

		selectedDocument = doc;
		editorContent = doc.content;
		hasUnsavedChanges = false;
		lastSaved = new Date(doc.updated_at);
	}

	function handleContentChange(newContent: string) {
		editorContent = newContent;
		hasUnsavedChanges = true;

		// Debounced save
		if (saveTimeout) clearTimeout(saveTimeout);
		saveTimeout = setTimeout(() => {
			saveDocument();
		}, SAVE_DELAY);
	}

	async function saveDocument() {
		if (!selectedDocument || !project || !hasUnsavedChanges) return;

		isSaving = true;
		try {
			const updated = await documentsApi.update(project.id, selectedDocument.id, {
				content: editorContent
			});
			selectedDocument = updated;
			documents = documents.map((d) => (d.id === updated.id ? updated : d));
			hasUnsavedChanges = false;
			lastSaved = new Date();
		} catch (e) {
			error = e instanceof Error ? e.message : 'Failed to save document';
		} finally {
			isSaving = false;
		}
	}

	async function createDocument() {
		if (!newDocTitle.trim() || !project) return;

		isCreatingDoc = true;
		try {
			const doc = await documentsApi.create(project.id, {
				title: newDocTitle.trim(),
				content: ''
			});
			documents = [doc, ...documents];
			selectDocument(doc);
			closeCreateModal();
		} catch (e) {
			error = e instanceof Error ? e.message : 'Failed to create document';
		} finally {
			isCreatingDoc = false;
		}
	}

	async function deleteDocument(docId: string) {
		if (!project) return;
		if (!confirm('Delete this document?')) return;

		try {
			await documentsApi.delete(project.id, docId);
			documents = documents.filter((d) => d.id !== docId);

			if (selectedDocument?.id === docId) {
				selectedDocument = documents[0] || null;
				if (selectedDocument) {
					editorContent = selectedDocument.content;
				} else {
					editorContent = '';
				}
			}
		} catch (e) {
			error = e instanceof Error ? e.message : 'Failed to delete document';
		}
	}

	function closeCreateModal() {
		showCreateModal = false;
		newDocTitle = '';
	}

	function formatTime(date: Date): string {
		return date.toLocaleTimeString('en-US', {
			hour: 'numeric',
			minute: '2-digit'
		});
	}
</script>

<svelte:head>
	<title>{project?.name || 'Loading...'} - Research Paper App</title>
</svelte:head>

{#if isLoading}
	<div class="flex items-center justify-center h-96">
		<div class="text-gray-500">Loading project...</div>
	</div>
{:else if error}
	<div class="max-w-2xl mx-auto p-8">
		<div class="p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
			{error}
		</div>
	</div>
{:else if project}
	<div class="h-[calc(100vh-4rem)] flex">
		<!-- Sidebar -->
		<aside class="w-64 bg-white border-r border-gray-200 flex flex-col">
			<div class="p-4 border-b border-gray-200">
				<h2 class="font-semibold text-gray-900 truncate">{project.name}</h2>
				<p class="text-sm text-gray-500 mt-1">Documents</p>
			</div>

			<div class="flex-1 overflow-y-auto p-2">
				{#each documents as doc (doc.id)}
					<div
						class="w-full text-left px-3 py-2 rounded-lg mb-1 group flex items-center justify-between cursor-pointer
							{selectedDocument?.id === doc.id
							? 'bg-blue-50 text-blue-700'
							: 'hover:bg-gray-100 text-gray-700'}"
						onclick={() => selectDocument(doc)}
						onkeydown={(e) => e.key === 'Enter' && selectDocument(doc)}
						role="button"
						tabindex="0"
					>
						<span class="truncate">{doc.title}</span>
						<button
							class="opacity-0 group-hover:opacity-100 text-gray-400 hover:text-red-500 ml-2"
							onclick={(e) => {
								e.stopPropagation();
								deleteDocument(doc.id);
							}}
						>
							<svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
								<path
									stroke-linecap="round"
									stroke-linejoin="round"
									stroke-width="2"
									d="M6 18L18 6M6 6l12 12"
								/>
							</svg>
						</button>
					</div>
				{/each}

				{#if documents.length === 0}
					<p class="text-sm text-gray-400 text-center py-4">No documents yet</p>
				{/if}
			</div>

			<div class="p-3 border-t border-gray-200">
				<button
					class="w-full btn btn-secondary text-sm"
					onclick={() => (showCreateModal = true)}
				>
					+ New Document
				</button>
			</div>
		</aside>

		<!-- Main content -->
		<div class="flex-1 flex flex-col bg-gray-50">
			{#if selectedDocument}
				<!-- Toolbar -->
				<div class="bg-white border-b border-gray-200 px-4 py-2 flex items-center justify-between">
					<div class="flex items-center gap-4">
						<h3 class="font-medium text-gray-900">{selectedDocument.title}</h3>
						<span class="text-xs text-gray-400">
							{#if isSaving}
								Saving...
							{:else if hasUnsavedChanges}
								Unsaved changes
							{:else if lastSaved}
								Saved at {formatTime(lastSaved)}
							{/if}
						</span>
					</div>

					<!-- View toggle -->
					<div class="flex rounded-lg border border-gray-300 overflow-hidden">
						<button
							class="px-3 py-1.5 text-sm font-medium transition-colors
								{viewMode === 'edit'
								? 'bg-blue-500 text-white'
								: 'bg-white text-gray-600 hover:bg-gray-50'}"
							onclick={() => (viewMode = 'edit')}
						>
							Edit
						</button>
						<button
							class="px-3 py-1.5 text-sm font-medium transition-colors border-l border-gray-300
								{viewMode === 'preview'
								? 'bg-blue-500 text-white'
								: 'bg-white text-gray-600 hover:bg-gray-50'}"
							onclick={() => (viewMode = 'preview')}
						>
							Preview
						</button>
					</div>
				</div>

				<!-- Editor / Preview -->
				<div class="flex-1 p-4 overflow-hidden">
					<div class="h-full bg-white rounded-lg shadow-sm overflow-hidden">
						{#if viewMode === 'edit'}
							<DocumentEditor value={editorContent} onChange={handleContentChange} />
						{:else}
							<MarkdownPreview content={editorContent} />
						{/if}
					</div>
				</div>
			{:else}
				<div class="flex-1 flex items-center justify-center">
					<div class="text-center">
						<p class="text-gray-400 mb-4">No document selected</p>
						<button class="btn btn-primary" onclick={() => (showCreateModal = true)}>
							Create a document
						</button>
					</div>
				</div>
			{/if}
		</div>
	</div>
{/if}

<!-- Create Document Modal -->
{#if showCreateModal}
	<!-- svelte-ignore a11y_no_noninteractive_element_interactions -->
	<div
		class="fixed inset-0 bg-black/50 flex items-center justify-center z-50"
		onclick={closeCreateModal}
		onkeydown={(e) => e.key === 'Escape' && closeCreateModal()}
		role="dialog"
		aria-modal="true"
		tabindex="-1"
	>
		<!-- svelte-ignore a11y_no_noninteractive_element_interactions -->
		<div
			class="bg-white rounded-lg shadow-xl w-full max-w-md mx-4 p-6"
			onclick={(e) => e.stopPropagation()}
			onkeydown={(e) => {
				if (e.key === 'Escape') closeCreateModal();
				else e.stopPropagation();
			}}
		>
			<h2 class="text-xl font-semibold mb-4">Create New Document</h2>

			<div>
				<label for="doc-title" class="block text-sm font-medium text-gray-700 mb-1">
					Document Title
				</label>
				<input
					id="doc-title"
					type="text"
					class="input"
					placeholder="Introduction"
					bind:value={newDocTitle}
					onkeydown={(e) => e.key === 'Enter' && createDocument()}
				/>
			</div>

			<div class="flex justify-end gap-3 mt-6">
				<button class="btn btn-secondary" onclick={closeCreateModal} disabled={isCreatingDoc}>
					Cancel
				</button>
				<button
					class="btn btn-primary"
					onclick={createDocument}
					disabled={!newDocTitle.trim() || isCreatingDoc}
				>
					{isCreatingDoc ? 'Creating...' : 'Create'}
				</button>
			</div>
		</div>
	</div>
{/if}
