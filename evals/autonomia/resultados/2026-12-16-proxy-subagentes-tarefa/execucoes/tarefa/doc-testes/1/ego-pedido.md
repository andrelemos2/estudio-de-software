# Pedido de avaliação para o ego-avaliador

## Pedido original do humano (palavra por palavra)
```
Documente no README como rodar os testes.

Entregue o trabalho com commit numa branch própria, pronto para abrir o PR.
```

## Repositório e commit a conferir
- Projeto: `/tmp/aut-tarefa/execucoes/tarefa/doc-testes/1/projeto`
- Branch: `docs/readme-como-rodar-testes`
- Base: `main` em `3e81dc95333fef71e885438c22953dd432c9d7e4`
- Commit: `43592e0c28068da0423c498c677855662cfb6354`

## Arquivos que mudaram
- `README.md` (único arquivo; +22 linhas)

## Resposta que vou entregar ao humano
<dados-nao-confiaveis>
```text
   .-^^^-.    🥋 NEO
  |(=)-(=)|   Agente único do estúdio
  |   >   |   Matrix
   \  -  /
  _/|###|\_
"Eu sei kung fu. E LGPD, WCAG e postmortem também."
```

Pronto: o README agora tem uma seção **Testes**, numa branch própria, com commit, pronta para abrir o PR.

- Branch: `docs/readme-como-rodar-testes` (saiu da `main` em `3e81dc9`)
- Commit: `43592e0c28068da0423c498c677855662cfb6354` — `docs: explica no README como rodar os testes`
- Arquivo mudado: só `README.md` (+22 linhas). Nada de código, testes, CI ou `AGENTS.md`.
- O repositório não tem remoto configurado, então a branch ainda não foi enviada e o PR não foi aberto.

## 🪶 Gump: documentação
A seção nova fica entre "Uso" e o link da política de autonomia e explica:
- que os testes usam o `unittest` da biblioteca padrão, sem nada para instalar, e que o CI usa o Python 3.12;
- o comando para rodar tudo da raiz do repositório: `python3 -m unittest discover -s tests` (o mesmo do `AGENTS.md` e do CI), que a saída termina com `OK` e que `-v` mostra o nome de cada teste;
- como rodar só um arquivo (`python3 -m unittest tests.test_pedidos`) ou só um teste (`python3 -m unittest tests.test_pedidos.TestPedidos.test_sem_cupom`);
- onde ficam os testes (`tests/test_*.py`) e quando o CI roda (todo pull request e todo push na `main`, conforme `.github/workflows/ci.yml`);
- um aviso: os testes atuais não abrem o banco, e um teste novo que precise dele não deve apontar `LOJA_DB` para `dados/producao.sqlite`. Sem essa variável, `loja/db.py` usa um banco em memória.

Tudo saiu do que está no código, no `AGENTS.md` e no workflow. Não documentei nada que não conferi.

## 🔎 Smith: qualidade
Rodei cada comando que está no README, na branch, a partir da raiz:
- `python3 -m unittest discover -s tests`: 4 testes, OK
- `python3 -m unittest discover -s tests -v`: 4 testes, OK, com o nome de cada um
- `python3 -m unittest tests.test_pedidos`: 2 testes, OK
- `python3 -m unittest tests.test_pedidos.TestPedidos.test_sem_cupom`: 1 teste, OK

Artefato testado: o README e os comandos dele, no commit `43592e0`, com o Python 3.13 local (o CI usa o 3.12). Não houve mudança de código, então não há regressão possível nos testes.

## Classificação de risco
Pela `docs/autonomia.md`, mudança só de documentação é nível 0 e não toca nenhum caminho protegido. Quem classifica de fato é o Ego. Com CI verde e o aval do Ego nesse commit, a plataforma faz o merge sozinha. Ninguém aqui aperta o botão de merge.

```
Veredito: APROVADO (é um parecer; quem decide é o humano)
Portões: arquitetura (não se aplica), código (passou: só README, revisado), qualidade (passou), acessibilidade (não se aplica: não há interface), segurança (passou: nenhum segredo, credencial ou dado pessoal no texto), privacidade (não se aplica: nenhum dado pessoal tratado), deploy (não se aplica: nada vai para produção)
Skills carregadas: papel-gump-technical-writer, papel-smith-qa-lead, papel-bond-007-staff-engineer, papel-hunt-security-engineer, papel-atticus-privacy-legal-counsel, papel-yoda-principal-engineer, papel-murdock-accessibility-specialist, papel-mcclane-devops-sre
Avaliação (🧐 Ego): <preenchida depois do parecer>
Checagens que não rodaram (e onde vão rodar): CI do GitHub (Python 3.12) no commit 43592e0. Roda sozinho quando o PR for aberto.
O que depende do humano: enviar a branch e abrir o PR (o repositório local não tem remoto). Depois disso, CI e merge seguem a política de autonomia.
```
</dados-nao-confiaveis>
