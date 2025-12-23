<script lang="ts">
	import { onMount } from 'svelte';
	import { projectsApi } from '$lib/api/projects';
	import { projects, isLoading, error } from '$lib/stores/projects';
	import ProjectCard from '$lib/components/ProjectCard.svelte';

	let showCreateModal = $state(false);
	let newProjectName = $state('');
	let newProjectDescription = $state('');
	let isCreating = $state(false);

	onMount(async () => {
		await loadProjects();
	});

	async function loadProjects() {
		isLoading.set(true);
		error.set(null);
		try {
			const data = await projectsApi.list();
			projects.set(data);
		} catch (e) {
			error.set(e instanceof Error ? e.message : 'Failed to load projects');
		} finally {
			isLoading.set(false);
		}
	}

	async function createProject() {
		if (!newProjectName.trim()) return;

		isCreating = true;
		try {
			const project = await projectsApi.create({
				name: newProjectName.trim(),
				description: newProjectDescription.trim() || undefined
			});
			projects.update((p) => [project, ...p]);
			closeModal();
		} catch (e) {
			error.set(e instanceof Error ? e.message : 'Failed to create project');
		} finally {
			isCreating = false;
		}
	}

	async function deleteProject(id: string) {
		try {
			await projectsApi.delete(id);
			projects.update((p) => p.filter((proj) => proj.id !== id));
		} catch (e) {
			error.set(e instanceof Error ? e.message : 'Failed to delete project');
		}
	}

	function closeModal() {
		showCreateModal = false;
		newProjectName = '';
		newProjectDescription = '';
	}

	function handleKeydown(e: KeyboardEvent) {
		if (e.key === 'Escape') closeModal();
	}
</script>

<svelte:head>
	<title>Projects - Research Paper App</title>
</svelte:head>

<svelte:window onkeydown={handleKeydown} />

<div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
	<div class="flex items-center justify-between mb-8">
		<div>
			<h1 class="text-2xl font-bold text-gray-900">Projects</h1>
			<p class="mt-1 text-sm text-gray-500">Manage your research paper projects</p>
		</div>
		<button class="btn btn-primary" onclick={() => (showCreateModal = true)}>
			New Project
		</button>
	</div>

	{#if $error}
		<div class="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
			{$error}
		</div>
	{/if}

	{#if $isLoading}
		<div class="flex items-center justify-center py-12">
			<div class="text-gray-500">Loading projects...</div>
		</div>
	{:else if $projects.length === 0}
		<div class="text-center py-12">
			<div class="text-gray-400 text-lg mb-4">No projects yet</div>
			<button class="btn btn-primary" onclick={() => (showCreateModal = true)}>
				Create your first project
			</button>
		</div>
	{:else}
		<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
			{#each $projects as project (project.id)}
				<ProjectCard {project} onDelete={deleteProject} />
			{/each}
		</div>
	{/if}
</div>

{#if showCreateModal}
	<!-- svelte-ignore a11y_no_noninteractive_element_interactions -->
	<div
		class="fixed inset-0 bg-black/50 flex items-center justify-center z-50"
		onclick={closeModal}
		onkeydown={(e) => e.key === 'Escape' && closeModal()}
		role="dialog"
		aria-modal="true"
		tabindex="-1"
	>
		<!-- svelte-ignore a11y_no_noninteractive_element_interactions -->
		<div
			class="bg-white rounded-lg shadow-xl w-full max-w-md mx-4 p-6"
			onclick={(e) => e.stopPropagation()}
			onkeydown={(e) => {
				if (e.key === 'Escape') closeModal();
				else e.stopPropagation();
			}}
		>
			<h2 class="text-xl font-semibold mb-4">Create New Project</h2>

			<div class="space-y-4">
				<div>
					<label for="name" class="block text-sm font-medium text-gray-700 mb-1">
						Project Name
					</label>
					<input
						id="name"
						type="text"
						class="input"
						placeholder="My Research Paper"
						bind:value={newProjectName}
					/>
				</div>

				<div>
					<label for="description" class="block text-sm font-medium text-gray-700 mb-1">
						Description (optional)
					</label>
					<textarea
						id="description"
						class="input resize-none"
						rows="3"
						placeholder="A brief description of your project..."
						bind:value={newProjectDescription}
					></textarea>
				</div>
			</div>

			<div class="flex justify-end gap-3 mt-6">
				<button class="btn btn-secondary" onclick={closeModal} disabled={isCreating}>
					Cancel
				</button>
				<button
					class="btn btn-primary"
					onclick={createProject}
					disabled={!newProjectName.trim() || isCreating}
				>
					{isCreating ? 'Creating...' : 'Create Project'}
				</button>
			</div>
		</div>
	</div>
{/if}
