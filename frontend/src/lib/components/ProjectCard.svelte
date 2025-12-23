<script lang="ts">
	import type { Project } from '$lib/types/project';

	interface Props {
		project: Project;
		onDelete?: (id: string) => void;
	}

	let { project, onDelete }: Props = $props();

	const statusColors: Record<string, string> = {
		draft: 'bg-gray-100 text-gray-700',
		in_progress: 'bg-blue-100 text-blue-700',
		review: 'bg-yellow-100 text-yellow-700',
		completed: 'bg-green-100 text-green-700'
	};

	const statusLabels: Record<string, string> = {
		draft: 'Draft',
		in_progress: 'In Progress',
		review: 'Review',
		completed: 'Completed'
	};

	function formatDate(dateString: string): string {
		return new Date(dateString).toLocaleDateString('en-US', {
			month: 'short',
			day: 'numeric',
			year: 'numeric'
		});
	}

	function handleDelete(e: Event) {
		e.preventDefault();
		e.stopPropagation();
		if (onDelete && confirm(`Delete project "${project.name}"?`)) {
			onDelete(project.id);
		}
	}
</script>

<a href="/projects/{project.id}" class="card block p-5 hover:shadow-md transition-shadow group">
	<div class="flex items-start justify-between gap-4">
		<div class="flex-1 min-w-0">
			<h3 class="font-semibold text-lg text-gray-900 truncate group-hover:text-blue-600">
				{project.name}
			</h3>
			{#if project.description}
				<p class="mt-1 text-sm text-gray-500 line-clamp-2">
					{project.description}
				</p>
			{/if}
		</div>
		<span class="px-2.5 py-0.5 text-xs font-medium rounded-full {statusColors[project.status]}">
			{statusLabels[project.status]}
		</span>
	</div>

	<div class="mt-4 flex items-center justify-between text-xs text-gray-400">
		<span>Updated {formatDate(project.updated_at)}</span>
		<button
			onclick={handleDelete}
			class="opacity-0 group-hover:opacity-100 text-red-500 hover:text-red-700 transition-opacity"
		>
			Delete
		</button>
	</div>
</a>
