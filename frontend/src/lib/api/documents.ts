import { api } from './client';
import type { Document, DocumentCreate, DocumentUpdate, DocumentVersion } from '$lib/types/document';

export const documentsApi = {
	list: (projectId: string) =>
		api.get<Document[]>(`/projects/${projectId}/documents`),

	get: (projectId: string, documentId: string) =>
		api.get<Document>(`/projects/${projectId}/documents/${documentId}`),

	create: (projectId: string, data: DocumentCreate) =>
		api.post<Document>(`/projects/${projectId}/documents`, data),

	update: (projectId: string, documentId: string, data: DocumentUpdate) =>
		api.patch<Document>(`/projects/${projectId}/documents/${documentId}`, data),

	delete: (projectId: string, documentId: string) =>
		api.delete(`/projects/${projectId}/documents/${documentId}`),

	listVersions: (projectId: string, documentId: string) =>
		api.get<DocumentVersion[]>(`/projects/${projectId}/documents/${documentId}/versions`)
};
