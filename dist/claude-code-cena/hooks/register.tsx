// Estúdio de Software: personagem em cena (extra opcional para o Claude Code).
// Mostra, acima do prompt, o retrato colorido de cada agente do estúdio que
// está trabalhando, piscando os olhos. Só desenha: não lê arquivos, não usa
// rede, não roda comandos e não muda o que os agentes fazem.
import { atom, read, update } from 'claude-code'
import type { Register, Timer } from 'claude-code'

import type { EmCena } from '../types'
import { ELENCO } from './elenco'

const emCena = atom({ plugin: 'fabrica-cena', key: 'emCena' } as const, [] as EmCena[])
const quadro = atom({ plugin: 'fabrica-cena', key: 'quadro' } as const, 0)
const GIRO = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']

export const register: Register = on => {
  let timer: Timer | undefined

  on('agent.spawn', async ($, e, next) => {
    const r = await next(e)
    const slug = e.subagentType.replace(/^fabrica:/, '')
    if ('agentId' in r && r.agentId && e.subagentType.startsWith('fabrica:') && ELENCO[slug]) {
      const agentId = r.agentId
      await update($, emCena, lista => [...lista.filter(a => a.agentId !== agentId), { agentId, slug }])
      timer ??= $.clock.every(400, () => void update($, quadro, n => n + 1))
    }
    return r
  }).catch(($, e, next) => next(e))

  on('agent.report', async ($, e, next) => {
    const lista = await update($, emCena, l => l.filter(a => a.agentId !== e.agentId))
    if (lista.length === 0 && timer) {
      timer.cancel()
      timer = undefined
    }
    return next(e)
  }).catch(($, e, next) => next(e))

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const lista = (await read($, emCena)).filter(a => ELENCO[a.slug])
    if (e.props.hasSurvey || lista.length === 0) return next(e)
    const n = await read($, quadro)
    const { Box, Text } = $.ui.resolve(e)
    // Retrato inteiro quando cabe; uma linha por agente quando são muitos.
    const inteiro = lista.length * 6 <= Math.max(e.props.maxRows - 2, 0)
    return (
      <Box flexDirection="column">
        {lista.map(({ agentId, slug }) => {
          const a = ELENCO[slug]!
          const piscando = (n + a.fase) % 9 === 0
          const arte = piscando ? a.piscando : a.retrato
          const giro = GIRO[n % GIRO.length]
          if (!inteiro) {
            return (
              <Box key={agentId}>
                <Text color={a.cor}>{`${a.emoji} ${a.nome} ${(arte[1] ?? '').trim()}  ${a.papel}  ${giro}`}</Text>
              </Box>
            )
          }
          const direita = [`${a.emoji} ${a.nome.toUpperCase()}`, a.papel, a.filme, '', `${giro} em cena`]
          return (
            <Box key={agentId} flexDirection="column">
              {arte.map((linha, i) => (
                <Text color={a.cor}>{linha.padEnd(14) + (direita[i] ?? '')}</Text>
              ))}
            </Box>
          )
        })}
      </Box>
    )
  })
}
