/** Visual state is independent of navigation. Never infer execution from a timer. */
export type CompanionState = 'idle' | 'greeting' | 'listening' | 'thinking' | 'speaking' | 'working' | 'curious' | 'happy' | 'protective' | 'sleeping' | 'error' | 'offline';
export type ExperienceMode = 'companion' | 'chat' | 'focus' | 'ambient';
export const stateLabels: Record<CompanionState, string> = {
  idle: 'Estou por aqui', greeting: 'Bom ter você aqui', listening: 'Ouvindo', thinking: 'Aguardando resposta', speaking: 'Falando', working: 'Em execução', curious: 'Pode escrever', happy: 'Resposta recebida', protective: 'Aguardando sua autorização', sleeping: 'Em descanso', error: 'Não foi possível concluir', offline: 'IA desconectada'
};
export function createCompanionState(render: (state: CompanionState) => void) {
  let current: CompanionState = 'idle';
  return { get current() { return current; }, set(next: CompanionState) { if (next !== current) { current = next; render(next); } } };
}
