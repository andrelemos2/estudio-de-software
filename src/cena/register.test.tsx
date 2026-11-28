import { expect, mock, test } from 'claude-code/testing'

const BANDA = {
  plugin: 'fabrica-cena',
  component: 'AbovePrompt',
  props: { hasSurvey: false, isCollapsed: false, isWorking: true, maxRows: 30, bodyColumns: 80, scroll: { offset: 0, bodyRows: 30 }, view: {} },
} as const

test('o personagem entra em cena e sai ao entregar, em todo terminal e app', async ($, on) => {
  on('agent.spawn', () => ({ model: 'sonnet', agentId: 'a1' }))
  on('agent.report', (_, e) => ({ text: e.text }))

  await $.agent.spawn({ prompt: 'testar o login', subagentType: 'fabrica:smith-qa-lead' } as never)

  for (const surface of ['terminal', 'desktop'] as const) {
    const ui = await $.ui.mount({ ...BANDA, surface })
    expect((await ui.find({ type: 'Text', text: /SMITH/ }))?.text).toContain('🔎 SMITH')
    expect((await ui.find({ type: 'Text', text: /QA Lead/ }))?.text).toContain('QA Lead')
    await ui.unmount()
  }

  await $.agent.report({ agentId: 'a1', subagentType: 'fabrica:smith-qa-lead', provider: { plugin: 'fabrica', tier: 'user' } as never, status: 'completed', text: 'ok' })
  const ui = await $.ui.mount({ ...BANDA, surface: 'terminal' })
  expect(await ui.find({ type: 'Text', text: /SMITH/ })).toBeUndefined()
  await ui.unmount()
})

test('agente que não é da fábrica não aparece', async ($, on) => {
  on('agent.spawn', () => ({ model: 'sonnet', agentId: 'b1' }))
  await $.agent.spawn({ prompt: 'procurar', subagentType: 'Explore' } as never)
  const ui = await $.ui.mount({ ...BANDA, surface: 'terminal' })
  expect(await ui.find({ type: 'Text' })).toBeUndefined()
  await ui.unmount()
})

test('o retrato se mexe: os olhos piscam com o tempo', async ($, on) => {
  const relogio = mock.clock(on)
  on('agent.spawn', () => ({ model: 'sonnet', agentId: 'c1' }))
  await $.agent.spawn({ prompt: 'revisar', subagentType: 'fabrica:atticus-privacy-legal-counsel' } as never)

  const olhos = new Set<string>()
  for (let i = 0; i < 12; i++) {
    const ui = await $.ui.mount({ ...BANDA, surface: 'terminal' })
    const linha = await ui.find({ type: 'Text', text: /\(.\)-\(.\)/ })
    olhos.add(linha?.text.slice(0, 10) ?? '')
    await ui.unmount()
    await relogio.advance(400)
  }
  expect(olhos.has(' |(o)-(o)|')).toBe(true)
  expect(olhos.has(' |(-)-(-)|')).toBe(true)
})
