import type { ChatResponse } from '../types/chat';

const API_BASE_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000';

export async function login(): Promise<string> {
  const response = await fetch(
    `${API_BASE_URL}/api/v1/auth/login?username=demo&password=demo`,
    { method: 'POST' },
  );

  if (!response.ok) {
    throw new Error(`Login failed: ${await response.text()}`);
  }

  const payload = await response.json();
  return payload.access_token as string;
}

export async function ask(
  question: string,
  conversationId?: string,
): Promise<ChatResponse> {
  const token = localStorage.token ?? (localStorage.token = await login());
  const response = await fetch(`${API_BASE_URL}/api/v1/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({
      question,
      conversation_id: conversationId,
    }),
  });

  if (!response.ok) {
    throw new Error(await response.text());
  }

  return response.json();
}
