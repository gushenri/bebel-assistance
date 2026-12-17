/** Same-origin local proxy. Provider selection and secrets stay on the server. */
export type AgentReply = { status: 'received'; detail: string; ai_enabled: false } | { status: 'replied'; reply: string; ai_enabled: true; model: string };
export async function sendMessage(message: string, signal: AbortSignal): Promise<AgentReply> {
  const response = await fetch('/api/messages', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ message }), signal });
  if (!response.ok) throw new Error(response.status === 504 ? 'A resposta excedeu o tempo permitido. Tente novamente quando quiser.' : response.status === 503 ? 'O serviço de IA está indisponível. Confira a configuração da API local.' : 'Não foi possível obter uma resposta da API local.');
  const data = await response.json();
  if (data.status === 'received' && data.ai_enabled === false && typeof data.detail === 'string') return data;
  if (data.status === 'replied' && data.ai_enabled === true && typeof data.reply === 'string' && typeof data.model === 'string') return data;
  throw new Error('A API retornou uma resposta incompatível.');
}
