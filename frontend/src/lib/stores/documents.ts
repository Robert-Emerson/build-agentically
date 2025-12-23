import { writable } from 'svelte/store';
import type { Document } from '$lib/types/document';

export const documents = writable<Document[]>([]);
export const currentDocument = writable<Document | null>(null);
export const isDocumentLoading = writable(false);
export const documentError = writable<string | null>(null);
export const isSaving = writable(false);
export const lastSaved = writable<Date | null>(null);
