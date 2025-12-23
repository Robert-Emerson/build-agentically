<script>
	import '../app.css';

	let { children } = $props();
</script>

<div class="min-h-screen flex flex-col bg-gray-50">
	<header class="bg-white border-b border-gray-200">
		<div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
			<nav class="flex items-center justify-between h-16">
				<a href="/" class="font-semibold text-xl text-gray-900 hover:text-gray-700">
					Research Paper App
				</a>
				<div class="flex items-center gap-6">
					<a href="/projects" class="text-gray-600 hover:text-gray-900">Projects</a>
				</div>
			</nav>
		</div>
	</header>

	<main class="flex-1">
		{@render children()}
	</main>
</div>
