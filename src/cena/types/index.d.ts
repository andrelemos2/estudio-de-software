export type EmCena = { agentId: string; slug: string }

declare module 'claude-code' {
  interface PluginState {
    'fabrica-cena': { emCena: EmCena[]; quadro: number }
  }
}
