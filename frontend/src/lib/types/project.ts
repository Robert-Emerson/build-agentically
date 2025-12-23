export type ProjectStatus = 'draft' | 'in_progress' | 'review' | 'completed';

export interface Project {
	id: string;
	name: string;
	description: string | null;
	status: ProjectStatus;
	settings: Record<string, unknown>;
	created_at: string;
	updated_at: string;
}

export interface ProjectCreate {
	name: string;
	description?: string;
	settings?: Record<string, unknown>;
}

export interface ProjectUpdate {
	name?: string;
	description?: string;
	status?: ProjectStatus;
	settings?: Record<string, unknown>;
}
