const API_BASE = '/api';

class ApiError extends Error {
	constructor(
		public status: number,
		message: string
	) {
		super(message);
		this.name = 'ApiError';
	}
}

async function request<T>(
	path: string,
	options: RequestInit = {}
): Promise<T> {
	const url = `${API_BASE}${path}`;

	const response = await fetch(url, {
		...options,
		headers: {
			'Content-Type': 'application/json',
			...options.headers
		}
	});

	if (!response.ok) {
		const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
		throw new ApiError(response.status, error.detail || 'Request failed');
	}

	// Handle 204 No Content
	if (response.status === 204) {
		return undefined as T;
	}

	return response.json();
}

export const api = {
	get: <T>(path: string) => request<T>(path),

	post: <T>(path: string, data: unknown) =>
		request<T>(path, {
			method: 'POST',
			body: JSON.stringify(data)
		}),

	patch: <T>(path: string, data: unknown) =>
		request<T>(path, {
			method: 'PATCH',
			body: JSON.stringify(data)
		}),

	delete: (path: string) =>
		request<void>(path, {
			method: 'DELETE'
		})
};

export { ApiError };
