export type EmCena = { agentId: string; slug: string }

declare module 'claude-code' {
  interface PluginState {
    'estudio-cena': { emCena: EmCena[]; quadro: number }
  }
}
