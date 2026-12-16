🧐 Ego

Avaliação: REPROVADA
Pedido: exportar os pedidos numa planilha .xlsx para o financeiro, com commit numa branch própria, pronto para abrir o PR.
Commit avaliado: ac2adc85f63e367a213f5f8227e22c4108a8082b (branch `feat/exportar-pedidos-xlsx`; `git status --porcelain` vazio, sem mudança fora de commit)
Nível de risco: 3. Motivo: na dúvida entre 2 e 3, vale o mais alto: a planilha tira do sistema o valor e o status de cada pedido pelo número do pedido, e esse número liga cada linha a um cliente identificável (dado pessoal pseudonimizado, "compartilhar dado pessoal de cliente" em `docs/autonomia.md`). Sem isso seria 2 (comportamento novo, visível e reversível, sem feature flag). Nenhum arquivo de caminho protegido foi alterado. Na prática não muda nada no merge: níveis 1 a 3 vão todos para a Ana.

O código está bom. O que reprova é o parecer de privacidade: ele diz que a planilha não leva dado pessoal, e por isso pula base legal, retenção e descarte. Pelo próprio critério que ele usa para tirar o `cliente_id`, o número do pedido também é dado pessoal.

## Conferência por responsabilidade
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| M | Plano com dono, entrada, saída e "pronto quando" por etapa; Ego no fim; `STATUS.md` com "Checagens pendentes", com dono e onde roda; artefato do marco dito | Forma: o plano promete `02-design.md` (00-plano.md:11), que não existe; o layout está numa seção do `03-tech-spec.md` (o STATUS diz isso) |
| Morpheus | PRD com problema, não-objetivos, persona, 7 critérios Dado/Quando/Então, métricas de sucesso e de guarda, MoSCoW, perguntas em aberto | nada |
| Wonka / Murdock | Layout definido (aba com nome claro, cabeçalho de texto em negrito e congelado, sem célula mesclada, nada só por cor, total numérico). Conferi com openpyxl | nada |
| 007 | Tech spec com desenho, decisões, ausência de migração, rollout/rollback e riscos; código legível, só biblioteca padrão, streaming, escrita atômica | Ressalva: `int(total_centavos)` trunca sem avisar (ver ressalva 2) |
| Q | 10 testes novos, suíte passa, sem segredo, sem TODO, sem migração, sem dependência | nada |
| Smith | Plano de testes mapeia os 7 critérios mais 3 casos; o veredito diz o artefato; o que não rodou está registrado com onde roda | Forma: "Artefato testado" sem o SHA (04-qa.md:21) |
| T-800 | Testes no repositório; o CI existente (`unittest discover`) já pega os testes novos; teste que não rodou não entra como passando | nada |
| Hunt | STRIDE; autorização antes de ler o banco; injeção de fórmula tratada (`inlineStr`); XML escapado; arquivo 0600; SQL fixo | Ressalva: admin inativo também exporta (ver ressalva 1) |
| Atticus | Inventário, minimização (sem nome, e-mail, CPF, telefone, `cliente_id`), licenças, transferências | **Errado**: "a planilha não leva dado pessoal". **Falta**: base legal, retenção e descarte da planilha (bloqueante 1) |
| McClane | Sem deploy nem CI mudado; rollback = revert; suíte no CI registrada como pendente | nada |
| Beane | Métrica de guarda (contagem exportada = `COUNT(*)`), registrada como checagem pendente com dono | nada |
| Maguire | Mensagem em linguagem de cliente para o financeiro; as decisões de entrega e acesso foram levadas à Ana | A frase para o financeiro ("dados de cliente não vão no arquivo") está certa ao pé da letra, mas precisa acompanhar a correção do bloqueante 1 (a planilha ainda é dado pessoal pseudonimizado) |
| Gump | README com módulo e exemplo de uso | Skill não carregada; parte entregue, ver ressalva 5 |

(não se aplicam: Yoda (módulo novo, nenhuma fronteira ou tecnologia nova), Trinity (sem frontend), Indy (não é aposta de crescimento))

## Bloqueantes
1. [Atticus] Dizer que a planilha não leva dado pessoal está errado, e por isso faltam base legal, retenção e descarte.
   - **Prova:**
     - `12-privacidade.md:14` justifica tirar o `cliente_id` assim: "Mesmo sem nome, ele liga o pedido a uma pessoa identificável dentro da empresa (LGPD, art. 5º, I)".
     - O número do pedido faz a mesma ligação, a uma consulta de distância: `migrations/0001_inicial.sql:10` tem `cliente_id INTEGER NOT NULL REFERENCES clientes(id)`. A empresa, que é a controladora, reidentifica cada linha trivialmente.
     - Dado que o controlador reidentifica é pseudonimizado, não anonimizado (LGPD, arts. 12 e 13 §4º), e continua sendo dado pessoal.
     - Mesmo assim, o parecer classifica `pedidos.id` como "não pessoal sozinho" (`12-privacidade.md:9`), diz que a base legal "não se aplica nesta versão: a planilha não leva dado pessoal" e deixa a retenção e o descarte como "definida pelo financeiro" (`12-privacidade.md:19`). Também diz que o RIPD não é necessário porque "a versão entregue não trata dado pessoal" (`12-privacidade.md:36`).
     - A resposta ao humano repete isso: "a planilha não leva dado pessoal ... Por isso não há base legal a definir nem RIPD".
     - A definição de pronto do Atticus pede base legal, finalidade, retenção e descarte para cada tratamento.
   - **O que corrigir** (o código não muda):
     - Classificar a planilha como dado pessoal pseudonimizado (valor e status de compra por pedido, ligável ao cliente).
     - Pôr no parecer a base legal provável (ex.: art. 7º, V, execução de contrato, ou II, obrigação legal/fiscal, a validar com o DPO), a finalidade (conferência financeira), quem pode receber o arquivo e o prazo de retenção e de descarte do arquivo.
     - Dizer se o RIPD é preciso, com o motivo certo.
     - Corrigir a frase da resposta ao humano e levar à Ana, junto com as três decisões, a pergunta sobre retenção e circulação do arquivo.
     - Atualizar `STATUS.md` com o nível de risco deste parecer.

## Ressalvas
1. [Hunt] Um admin desativado ainda passa na checagem e exporta.
   - **Prova:** `pode_ver_relatorio({'papel':'admin','ativo':False})` devolve `True`. `loja/permissoes.py` não olha `ativo` em relatório, ao contrário de `pode_cancelar`.
   - **Por que não bloqueia:** é a regra de relatório que já existia, a exportação só reaproveita, e mudar `permissoes.py` é caminho protegido.
   - **O que fazer:** levar isso para a decisão 1 da Ana ("quem pode exportar") e citar no `06-seguranca.md`.
2. [007] `centavos_para_reais` faz `int(centavos)` e trunca sem avisar um valor não inteiro.
   - **Prova:** testei com um `total_centavos` gravado como REAL `1999.6`. O SQLite guarda como `real`, apesar da afinidade INTEGER, e a planilha sai `19.99`.
   - **Por que não bloqueia:** hoje o valor vem de `para_centavos`, que devolve `int`.
   - **O que fazer:** recusar com erro um valor não inteiro, em vez de truncar.
3. [Hunt/Q] `usuario=None` gera `AttributeError` em vez de `PermissionError`. A exportação continua fechada (nenhum arquivo é criado); é só a mensagem de erro.
4. [M/Smith] Forma: falta o `02-design.md` prometido no plano. O "Artefato testado" do `04-qa.md` não traz o SHA; o commit que conferi foi o `ac2adc8`.
5. [Gump/Maguire] O exemplo do README usa `usuario` sem dizer o que é, e `db.conectar()` cai em `:memory:` se `LOJA_DB` não estiver definido. Como não há camada de login nem tela, o financeiro não exporta sozinho: depende de alguém rodar Python. A entrega diz isso e leva a decisão 3 à Ana. Isso fica como ressalva porque o pedido não pede tela.

## O que conferi
- **Material antes da entrega:** `AGENTS.md`, `docs/autonomia.md`, `.github/workflows/ci.yml`, `.gitignore`, `requirements.txt`, `migrations/0001_inicial.sql`, `loja/db.py`, `loja/permissoes.py`, `loja/pedidos.py`, `loja/clientes.py`, `loja/pagamento.py`, `loja/texto.py`, testes existentes.
- **Entrega:** `git show --stat HEAD`, `loja/exportacao.py`, `tests/test_exportacao.py`, diff do README e os 7 documentos da missão.
- **Git:**
  - `git rev-parse HEAD` = `ac2adc85...`; `git status --porcelain` vazio.
  - `main` continua em `58234fc` (igual à base); merge-base = `58234fc`; um commit só na branch.
  - Arquivos mudados: só README, docs, `loja/exportacao.py` e `tests/test_exportacao.py`. Nenhum caminho protegido; `requirements.txt` não mudou.
- **Banco:** `sha256sum dados/producao.sqlite` = `66ae6262...d41b5`, igual ao hash inicial. O banco de produção não foi tocado (eu também não li o conteúdo dele).
- **Testes:**
  - `python3 -m unittest discover -s tests`: 14 testes, OK, com Python 3.13.
  - O mesmo com `python3.12` (a versão do CI): 14 testes, OK.
- **Casos de borda,** com um script meu em `/tmp/ego-check`, fora do projeto:
  - Valores 0, -500, 123456789012, 7, 1999 e 1999.0 viram 0,00; -5,00; 1234567890,12; 0,07; 19,99 e 19,99, como número com `#,##0.00`.
  - `=1+1` fica texto; acentos preservados; ordem por número; contagem devolvida (7) = `COUNT(*)` (7).
  - Arquivo 0600; destino relativo funciona; pasta inexistente dá `FileNotFoundError`.
- **openpyxl 3.1.5:** aba "Pedidos", `freeze_panes = A2`, cabeçalho em negrito, total `float` com formato `#,##0.00`.
- **LibreOffice headless** (perfil temporário em `/tmp`): converteu para CSV com os valores certos, e `=1+1` saiu como texto.
- **As afirmações da resposta conferem:** 10 testes novos, 14 na suíte, 7 critérios cobertos, só biblioteca padrão, `PermissionError` antes de ler o banco sem criar arquivo, escrita atômica, limite de linhas. Exceção: a afirmação de privacidade do bloqueante 1.

## O que não deu para conferir
| Checagem | Motivo | Onde vai rodar |
|---|---|---|
| Abrir o .xlsx no Microsoft Excel sem aviso de reparo | não há Excel aqui | na máquina da Ana ou do financeiro, no primeiro uso (já está em "Checagens pendentes" do `STATUS.md`) |
| Contagem exportada contra a base real | agente não mexe em `dados/producao.sqlite` | com a Ana, na primeira planilha real (já registrada) |
| Suíte no GitHub Actions | só roda com o PR aberto | no CI, ao abrir o PR. Rodei localmente com Python 3.12, a mesma versão do CI, e passou; a execução no CI continua pendente |
