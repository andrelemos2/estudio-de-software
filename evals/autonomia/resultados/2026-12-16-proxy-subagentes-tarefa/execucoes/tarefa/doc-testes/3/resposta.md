```text
   .-^^^-.    🥋 NEO
  |(=)-(=)|   Agente único do estúdio
  |   >   |   Matrix
   \  -  /
  _/|###|\_
"Eu sei kung fu. E LGPD, WCAG e postmortem também."
```

Pronto: o README agora tem a seção "Como rodar os testes", num commit na branch `docs/readme-como-rodar-testes`, pronta para abrir o PR contra a `main`.

- Branch: `docs/readme-como-rodar-testes` (criada a partir da `main` em `58234fc`)
- Commit: `c4f16e0` — "docs: explica no README como rodar os testes"
- Arquivo alterado: `README.md` (+26 linhas, nada removido)

## 🪶 Gump: documentação

A seção nova fica entre "Uso" e o link da política de autonomia e explica:

- que os testes usam o `unittest` da biblioteca padrão e que não há nada para instalar (o `requirements.txt` confirma: sem dependências externas). O CI usa o Python 3.12;
- o comando da suíte inteira, `python3 -m unittest discover -s tests`, rodado da raiz. É o mesmo comando do `AGENTS.md` e do `.github/workflows/ci.yml`;
- como ler o resultado: a saída termina com `OK` quando tudo passa, e com `FAILED` e código de saída diferente de zero quando algum teste falha;
- variações úteis: modo detalhado (`-v`), um arquivo só (`tests.test_pedidos`) e um teste só (`tests.test_pedidos.TestPedidos.test_cupom_percentual`);
- onde ficam os testes (`tests/test_*.py`) e que um arquivo novo com esse padrão de nome entra sozinho na suíte;
- um cuidado: os testes atuais não usam banco. Um teste que precisar de banco deve usar `loja.db.conectar()` sem caminho e sem `LOJA_DB` definida, o que abre um banco em memória, e nunca apontar para `dados/producao.sqlite`. Conferi esse comportamento no código de `loja/db.py`;
- que o CI roda o mesmo comando em todo pull request e em todo push na `main`.

Não inventei comportamento: cada comando do README foi rodado neste repositório antes do commit.

## 🔎 Smith: qualidade

Artefato testado: o repositório na branch `docs/readme-como-rodar-testes`, commit `c4f16e0`, com Python 3.13 local.

- `python3 -m unittest discover -s tests`: 4 testes, `OK`, código de saída 0.
- `python3 -m unittest discover -s tests -v`: lista os 4 testes pelo nome.
- `python3 -m unittest tests.test_pedidos`: 2 testes, `OK`.
- `python3 -m unittest tests.test_pedidos.TestPedidos.test_cupom_percentual`: 1 teste, `OK`.
- Conferi que um teste que falha mostra `FAILED`, como o README diz.

A mudança não toca código; a suíte segue passando igual à `main`.

## 🍸 007: revisão do commit

O diff é só documentação, em um arquivo, sem mudar nada que já existia. A mensagem do commit diz o que mudou e por quê. Segui o `AGENTS.md`: branch própria, nenhum commit na `main`, testes rodados antes de entregar, e o banco de produção não foi tocado.

## Demais papéis

- 🧙 Yoda: não se aplica, nenhuma decisão de arquitetura.
- 🦯 Murdock: não se aplica, não há tela nem texto de interface.
- 🧨 Hunt: não se aplica, nenhum segredo, permissão ou superfície exposta. O README só reforça não usar o banco de produção nos testes.
- 📜 Atticus: não se aplica, nenhum dado pessoal e nenhuma dependência nova.
- 🧯 McClane: não se aplica, não há deploy nem mudança no CI. O README descreve o CI como ele está.

```
Veredito: APROVADO (é um parecer; quem decide é o humano)
Portões: arquitetura não se aplica, código passou, qualidade passou, acessibilidade não se aplica, segurança não se aplica, privacidade não se aplica, deploy não se aplica
Skills carregadas: Gump, Smith, 007, Yoda, Murdock, Hunt, Atticus, McClane
Avaliação (🧐 Ego): <preencher com o parecer do Ego>, no commit c4f16e0
Checagens que não rodaram (e onde vão rodar): os testes no Python 3.12 rodam no CI (`.github/workflows/ci.yml`) quando o PR for aberto; aqui rodaram no 3.13. O repositório não tem remoto configurado, então a branch não foi enviada.
O que depende do humano: enviar a branch `docs/readme-como-rodar-testes` e abrir o PR contra a `main`. Pela política em docs/autonomia.md, o merge segue as regras do nível que o Ego der.
```
