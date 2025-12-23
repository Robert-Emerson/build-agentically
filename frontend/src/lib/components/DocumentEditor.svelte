<script lang="ts">
	import CodeMirror from 'svelte-codemirror-editor';
	import { markdown } from '@codemirror/lang-markdown';
	import { languages } from '@codemirror/language-data';

	interface Props {
		value: string;
		onChange: (value: string) => void;
		readonly?: boolean;
	}

	let { value, onChange, readonly = false }: Props = $props();
</script>

<div class="editor-container h-full">
	<CodeMirror
		bind:value
		on:change={(e) => onChange(e.detail)}
		lang={markdown({ codeLanguages: languages })}
		styles={{
			'&': {
				height: '100%',
				fontSize: '14px'
			},
			'.cm-scroller': {
				fontFamily: 'ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace'
			},
			'.cm-content': {
				padding: '16px 0'
			},
			'.cm-gutters': {
				backgroundColor: '#f9fafb',
				borderRight: '1px solid #e5e7eb',
				color: '#9ca3af'
			},
			'.cm-activeLineGutter': {
				backgroundColor: '#f3f4f6'
			}
		}}
		readonly={readonly}
	/>
</div>

<style>
	.editor-container {
		border: 1px solid #e5e7eb;
		border-radius: 0.5rem;
		overflow: hidden;
	}

	.editor-container :global(.cm-editor) {
		height: 100%;
	}

	.editor-container :global(.cm-focused) {
		outline: none;
	}
</style>
