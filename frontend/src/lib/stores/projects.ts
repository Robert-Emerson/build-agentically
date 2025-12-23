import { writable } from 'svelte/store';
import type { Project } from '$lib/types/project';

export const projects = writable<Project[]>([]);
export const currentProject = writable<Project | null>(null);
export const isLoading = writable(false);
export const error = writable<string | null>(null);
