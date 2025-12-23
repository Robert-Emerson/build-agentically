export interface Document {
	id: string;
	project_id: string;
	title: string;
	content: string;
	document_type: string;
	version: number;
	doc_metadata: Record<string, unknown>;
	created_at: string;
	updated_at: string;
}

export interface DocumentCreate {
	title: string;
	content?: string;
	document_type?: string;
	metadata?: Record<string, unknown>;
}

export interface DocumentUpdate {
	title?: string;
	content?: string;
	document_type?: string;
	metadata?: Record<string, unknown>;
	change_summary?: string;
}

export interface DocumentVersion {
	id: string;
	document_id: string;
	version_number: number;
	content: string;
	change_summary: string | null;
	created_by: string;
	created_at: string;
}
