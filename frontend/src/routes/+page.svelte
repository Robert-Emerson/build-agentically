<script lang="ts">
	import { goto } from '$app/navigation';
</script>

<svelte:head>
	<title>Research Paper App</title>
</svelte:head>

<div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
	<div class="text-center mb-16">
		<h1 class="text-4xl font-bold text-gray-900 mb-4">
			Research Paper Writing Assistant
		</h1>
		<p class="text-xl text-gray-500 max-w-2xl mx-auto mb-8">
			Collaborate with AI agents to write, refine, and polish your research papers.
		</p>
		<button class="btn btn-primary text-lg px-8 py-3" onclick={() => goto('/projects')}>
			Get Started
		</button>
	</div>

	<div class="grid md:grid-cols-3 gap-8">
		<div class="bg-white p-6 rounded-lg border border-gray-200">
			<div class="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center mb-4">
				<svg class="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
					<path
						stroke-linecap="round"
						stroke-linejoin="round"
						stroke-width="2"
						d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"
					/>
				</svg>
			</div>
			<h3 class="font-semibold text-lg mb-2">Multi-Agent Collaboration</h3>
			<p class="text-gray-500">
				ML Engineer, Data Scientist, and Research Writer agents work together on your paper.
			</p>
		</div>

		<div class="bg-white p-6 rounded-lg border border-gray-200">
			<div class="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center mb-4">
				<svg class="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
					<path
						stroke-linecap="round"
						stroke-linejoin="round"
						stroke-width="2"
						d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"
					/>
				</svg>
			</div>
			<h3 class="font-semibold text-lg mb-2">Smart Skills</h3>
			<p class="text-gray-500">
				Citation management, formatting, brainstorming, evaluation, and visualization tools.
			</p>
		</div>

		<div class="bg-white p-6 rounded-lg border border-gray-200">
			<div class="w-12 h-12 bg-purple-100 rounded-lg flex items-center justify-center mb-4">
				<svg class="w-6 h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
					<path
						stroke-linecap="round"
						stroke-linejoin="round"
						stroke-width="2"
						d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"
					/>
				</svg>
			</div>
			<h3 class="font-semibold text-lg mb-2">User Oversight</h3>
			<p class="text-gray-500">
				Checkpoint system ensures you stay in control of the writing process.
			</p>
		</div>
	</div>
</div>
