// One same-origin API client; server errors become readable messages.
export class ApiError extends Error {
  constructor(message, status) { super(message); this.status = status; }
}
export async function api(path, {method = 'GET', body} = {}) {
  const headers = {};
  if (body !== undefined && !(body instanceof FormData)) {
    headers['Content-Type'] = 'application/json'; body = JSON.stringify(body);
  }
  const response = await fetch('/api' + path, {method, headers, body, credentials:'same-origin'});
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const message = Array.isArray(data.detail) ? data.detail.map(x => x.msg).join('; ') : data.detail;
    throw new ApiError(message || `Request failed (${response.status}).`, response.status);
  }
  return data;
}
