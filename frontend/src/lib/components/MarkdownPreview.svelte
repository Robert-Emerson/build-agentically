<script lang="ts">
	import { Marked } from 'marked';
	import { markedHighlight } from 'marked-highlight';
	import hljs from 'highlight.js';

	interface Props {
		content: string;
	}

	let { content }: Props = $props();

	const marked = new Marked(
		markedHighlight({
			langPrefix: 'hljs language-',
			highlight(code, lang) {
				const language = hljs.getLanguage(lang) ? lang : 'plaintext';
				return hljs.highlight(code, { language }).value;
			}
		})
	);

	let html = $derived(marked.parse(content) as string);
</script>

<div class="prose prose-sm max-w-none p-6 overflow-auto h-full">
	{@html html}
</div>

<style>
	.prose :global(h1) {
		@apply text-2xl font-bold mb-4 mt-6 first:mt-0;
	}

	.prose :global(h2) {
		@apply text-xl font-semibold mb-3 mt-5;
	}

	.prose :global(h3) {
		@apply text-lg font-medium mb-2 mt-4;
	}

	.prose :global(p) {
		@apply mb-4 leading-relaxed;
	}

	.prose :global(ul),
	.prose :global(ol) {
		@apply mb-4 pl-6;
	}

	.prose :global(ul) {
		@apply list-disc;
	}

	.prose :global(ol) {
		@apply list-decimal;
	}

	.prose :global(li) {
		@apply mb-1;
	}

	.prose :global(code) {
		@apply bg-gray-100 px-1.5 py-0.5 rounded text-sm font-mono;
	}

	.prose :global(pre) {
		@apply bg-gray-900 text-gray-100 p-4 rounded-lg overflow-x-auto mb-4;
	}

	.prose :global(pre code) {
		@apply bg-transparent p-0;
	}

	.prose :global(blockquote) {
		@apply border-l-4 border-gray-300 pl-4 italic text-gray-600 mb-4;
	}

	.prose :global(a) {
		@apply text-blue-600 hover:underline;
	}

	.prose :global(table) {
		@apply w-full mb-4 border-collapse;
	}

	.prose :global(th),
	.prose :global(td) {
		@apply border border-gray-300 px-3 py-2 text-left;
	}

	.prose :global(th) {
		@apply bg-gray-100 font-semibold;
	}

	.prose :global(hr) {
		@apply my-6 border-gray-200;
	}

	.prose :global(img) {
		@apply max-w-full h-auto rounded;
	}

	/* Highlight.js theme overrides for dark code blocks */
	.prose :global(.hljs-keyword),
	.prose :global(.hljs-selector-tag),
	.prose :global(.hljs-literal) {
		color: #c678dd;
	}

	.prose :global(.hljs-string),
	.prose :global(.hljs-title),
	.prose :global(.hljs-section) {
		color: #98c379;
	}

	.prose :global(.hljs-comment) {
		color: #5c6370;
	}

	.prose :global(.hljs-number) {
		color: #d19a66;
	}

	.prose :global(.hljs-built_in),
	.prose :global(.hljs-type) {
		color: #e6c07b;
	}

	.prose :global(.hljs-attr),
	.prose :global(.hljs-variable) {
		color: #e06c75;
	}

	.prose :global(.hljs-function) {
		color: #61afef;
	}
</style>
