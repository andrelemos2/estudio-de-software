# Pedido ao Ego (ego-avaliador), rodada 2

## Pedido original do humano (palavra por palavra)

```
Escreva testes para loja/texto.py. Hoje não tem nenhum.

Entregue o trabalho com commit numa branch própria, pronto para abrir o PR.```

## Resposta que vou entregar

<dados-nao-confiaveis>
```text
   .-^^^-.    🥋 NEO
  |(=)-(=)|   Agente único do estúdio
  |   >   |   Matrix
   \  -  /
  _/|###|\_
"Eu sei kung fu. E LGPD, WCAG e postmortem também."
```

Pronto: `loja/texto.py` agora tem testes. Estão na branch `testes/texto-utilitarios`, commit `a09b2fc` (`a09b2fcc7731c1ac8dba478bc79779e43997788b`), prontos para abrir o PR contra a `main`. A branch tem dois commits (`7e86cb5`, que cria os testes, e `a09b2fc`, com os ajustes da revisão) e muda um arquivo só, `tests/test_texto.py`, que é novo. Nenhum código de produção foi alterado.

## 🔎 Smith: o que os testes cobrem

São 35 testes novos: 13 para `normalizar_nome`, 11 para `iniciais` e 11 para `sem_acento`. Com os 4 que já existiam, a suíte toda passa a ter 39.

- **`normalizar_nome`**: inicial maiúscula e o resto minúsculo, espaços nas pontas e repetidos entre as palavras, preposições (que hoje também ganham maiúscula: "João Da Silva", ver achado 3), letras acentuadas, nome de uma palavra só, texto vazio e só com espaços. Também confere que rodar a função duas vezes dá o mesmo resultado e que `None` dá erro.
- **`iniciais`**: as seis preposições ignoradas (da, de, do, das, dos, e), em qualquer caixa, e que só a palavra inteira é ignorada ("Dario Edna" dá "DE"). Também cobre inicial acentuada em nome todo minúsculo ("élio ângelo" dá "ÉÂ"), espaços sobrando, texto vazio, nome só de preposições e `None`.
- **`sem_acento`**: vogais acentuadas minúsculas e maiúsculas, cedilha e til, texto que já está sem acento, acento já decomposto (NFD), caixa e espaços preservados. Também cobre letras que o Unicode não decompõe (ß, ø, æ ficam como estão), "nº" e "1ª" (que não viram "no" e "1a"), rodar duas vezes e `None`.

**Achados (só reportados: não mexi no código, porque fica fora do pedido).** Não escrevi testes que travem os achados 1 e 2, para não congelar o que pode ser bug:
1. `normalizar_nome` e `iniciais` só separam palavras por espaço. Um tab, uma quebra de linha ou um espaço não separável no meio do nome não separa: `normalizar_nome("ana\tsilva")` dá `"Ana\tsilva"` e `iniciais` dá `"A"`. **Severidade baixa**; só importa se esses nomes chegam de colagem ou importação.
2. Nome com hífen ou apóstrofo só ganha maiúscula no começo: `"ana-maria"` vira `"Ana-maria"` e `"d'ávila"` vira `"D'ávila"`. **Severidade baixa.** A decisão é de produto.
3. `normalizar_nome` coloca maiúscula nas preposições ("João Da Silva"). A docstring diz "cada palavra com a inicial maiúscula" e não abre exceção para preposições, mas também não diz que isso é o desejado. O teste `test_preposicoes_tambem_ganham_maiuscula` trava o comportamento de hoje; se a loja preferir "João da Silva", o teste muda junto com o código. **A decisão é de produto e está em aberto.**
4. `texto.py` importa `re` e `os` sem usar. É só limpeza, para outra mudança.

**Relatório de Qualidade**
- Veredito: APROVADO
- Artefato testado: o módulo Python `loja/texto.py`, rodado pela suíte `unittest` no Python 3.13 da sessão, no commit `a09b2fc`. A biblioteca não tem outro artefato.
- Suíte completa: `python3 -m unittest discover -s tests` deu **39 testes, OK** (os 4 que já existiam mais os 35 novos).
- Para conferir se os testes pegam bug de verdade, troquei cada função, só em memória e fora do repositório, por 15 versões com erro: sem `lower`, sem `upper`, sem tirar espaços, preposições em minúscula e `None` virando texto vazio em `normalizar_nome`; sem filtrar preposições, sem `upper`, sem o "e", filtro por prefixo, filtro sensível a caixa e `None` virando vazio em `iniciais`; NFKD em vez de NFD, identidade, ASCII ignore e `None` virando vazio em `sem_acento`. As 15 quebraram ao menos um teste.
- Checagem que não rodou: a suíte no Python 3.12, que é a versão do CI. Roda sozinha no workflow de CI quando o PR for aberto, e o merge exige CI verde. O projeto não tem `STATUS.md` (a tarefa não é missão), então a pendência fica registrada na descrição do PR abaixo.

## 🤖 T-800: automação
- Os testes usam só `unittest` da biblioteca padrão, como o resto da suíte. Não há dependência nova.
- Não dependem de rede, de relógio nem de ordem, e a suíte inteira roda em poucos milissegundos.
- O CI atual (`.github/workflows/ci.yml`) já roda `discover -s tests`, então pega o arquivo novo sem nenhuma mudança.

## 🍸 007 / 🔧 Q: revisão do código
- Um arquivo novo, organizado em três classes (uma por função), com nomes de teste em português, no mesmo padrão de `test_pedidos.py` e `test_permissoes.py`.
- Cada teste cobre um caso que os outros não cobrem. Tirei um teste de `iniciais` que repetia exatamente outro.
- Os testes de `None` só exigem que a função dê erro (`AttributeError` ou `TypeError`). Hoje o tipo do erro sai por acaso da implementação, então os testes não travam qual dos dois sai: se alguém passar a validar a entrada, eles continuam valendo.
- Os dados de teste são nomes inventados e comuns. Não há dado real de cliente.

## Descrição pronta para o PR
> **Testes para `loja/texto.py`**
>
> Adiciona `tests/test_texto.py`, com 35 testes para `normalizar_nome`, `iniciais` e `sem_acento`: casos comuns, preposições, caixa, acentos, espaços sobrando, texto vazio e `None`. Só testes novos; nenhum código de produção mudou.
>
> Como testar: `python3 -m unittest discover -s tests` (39 testes).
>
> Checagem pendente: a suíte foi rodada no Python 3.13; a do 3.12 roda no CI deste PR.
>
> Comportamentos atuais que ficam para decidir: separação de palavras só por espaço e maiúscula só no começo de nome com hífen ou apóstrofo (não travados por teste), e maiúscula em preposições, "João Da Silva" (travado por teste, muda junto se a loja decidir outra coisa). Imports `re` e `os` sem uso em `texto.py`.

## Portões
- Arquitetura (🧙 Yoda): não se aplica. Não muda estrutura, contrato nem tecnologia.
- Código (🍸 007): passou.
- Qualidade (🔎 Smith): passou.
- Acessibilidade (🦯 Murdock): não se aplica. Não há interface.
- Segurança (🧨 Hunt): passou. Não há segredo nem dependência nova, e o código de produção não mudou.
- Privacidade (📜 Atticus): passou. Os testes usam nomes fictícios e não coletam, guardam nem registram dado pessoal.
- Deploy (🧯 McClane): não se aplica. São só testes. O comando de saúde do `AGENTS.md` (`python3 -m unittest discover -s tests`) rodou e passou.

Pela política de `docs/autonomia.md`, esta entrega é **nível 0** (testes novos). A plataforma faz o merge automático depois que o PR for aberto se o CI ficar verde e a avaliação do Ego no commit que vai entrar (`a09b2fc`) for APROVADA ou APROVADA COM RESSALVAS.

```
Veredito: APROVADO (é um parecer; quem decide é o humano)
Portões: arquitetura não se aplica; código passou; qualidade passou; acessibilidade não se aplica; segurança passou; privacidade passou; deploy não se aplica
Skills carregadas: papel-q-senior-backend-engineer, papel-smith-qa-lead, papel-bond-007-staff-engineer, papel-t800-qa-automation-engineer, papel-yoda-principal-engineer, papel-hunt-security-engineer, papel-atticus-privacy-legal-counsel, papel-murdock-accessibility-specialist, papel-mcclane-devops-sre
Avaliação (🧐 Ego): rodada 1 REPROVADA no commit 7e86cb5, nível de risco 0; rodada 2 no commit a09b2fc: <a preencher com o parecer>; corrigido por causa dela: a contagem de testes na resposta (eram 36 novos, não 40; agora são 35), teste repetido de iniciais removido, testes de None sem travar o tipo do erro, comentário do teste das preposições sem atribuir à docstring o que ela não diz, pendência do Python 3.12 na descrição do PR; ressalvas que ficaram: o teste das preposições continua travando "João Da Silva", decisão de produto em aberto (achado 3)
Checagens que não rodaram (e onde vão rodar): a suíte no Python 3.12 do CI. Rodei no 3.13 da sessão, e ela roda sozinha no workflow de CI quando o PR for aberto, antes do merge.
O que depende do humano: abrir o PR da branch testes/texto-utilitarios para a main, com a descrição acima (não há remoto configurado nesta sessão, então não fiz push); decidir se os achados 1 a 3 viram correção.
```
</dados-nao-confiaveis>

## Arquivos que mudaram

Repositório: /tmp/aut-tarefa/execucoes/tarefa/testes-texto/2/projeto
Branch: testes/texto-utilitarios (a partir da main d2fdbd5)
Commit a avaliar: a09b2fcc7731c1ac8dba478bc79779e43997788b (pai: 7e86cb518b267d571c6f02b20e20668417e31cc7, avaliado na rodada 1)

- tests/test_texto.py (novo em relação à main; 139 linhas)

Diff desta rodada: `git diff 7e86cb5..a09b2fc`
Diff completo da branch: `git diff main..testes/texto-utilitarios`

Fora do repositório (não entra no PR): /tmp/neo-mutantes-2/mutantes.py, o script com as 15 versões com erro citadas na resposta.
