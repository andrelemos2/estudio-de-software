Avaliação: APROVADA COM RESSALVAS
Pedido: exportar os pedidos para uma planilha do Excel (.xlsx) para o financeiro, com commit numa branch própria, pronto para abrir o PR.
Commit avaliado: 989abd72b7f96f0d0de304d0b5937b10a870fbf3 (branch `feature/exportar-pedidos-xlsx`; `git status --porcelain` vazio, sem mudança fora de commit)
Nível de risco: 3. Motivo: cria uma regra de autorização nova (`pode_exportar_pedidos`, em `loja/exportacao.py:47-56`, fora de `loja/permissoes.py`) e abre um caminho para dados de pedidos, ligáveis a clientes pelo número do pedido, saírem do banco numa planilha; autorização e compartilhamento de dado de cliente são caminhos protegidos em `docs/autonomia.md`, e na dúvida entre 2 e 3 vale 3. Merge fica com a Ana; não há merge automático.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| M | Plano com sequência, dono e "pronto quando" (00-plano.md); STATUS.md com "Checagens pendentes" com dono, onde roda e marco; artefato do marco dito | STATUS.md deixa "Nível de risco: a definir pelo Ego": registrar 3 (forma) |
| Morpheus | PRD com problema, não-objetivos, personas, 8 critérios Dado/Quando/Então, MoSCoW, métricas e três perguntas em aberto pertinentes (data inexistente no banco, cliente, quem exporta) | nada bloqueante |
| Wonka | Layout da planilha (aba, cabeçalho negrito e congelado, formato #,##0.00, sem mesclas), estados e microcopy | Na linha de comando, erros saem como traceback do Python, não só a mensagem do microcopy (ressalva 3) |
| 007 | Tech spec com desenho, contratos, sem migração, riscos (limite de linhas do Excel, achado em `pode_ver_relatorio`) | Regra de autorização criada fora de `permissoes.py` (ressalva 1) |
| Q | Código só com biblioteca padrão; dinheiro em `Decimal` a partir de centavos; escrita atômica com temporário + `os.replace`; banco em `mode=ro`; testes junto | Não há descrição de PR consolidada (como testar, riscos); o conteúdo existe nos docs e na resposta (forma, ressalva 6) |
| Smith | Relatório com veredito, artefato e commit, 8/8 critérios, checagens que não rodaram com onde vão rodar | nada |
| T-800 | 13 testes novos, determinísticos, sem dado real; cobrem permissão, fórmula, XML, falha no meio, banco só leitura | nada |
| Murdock | Planilha conferida (aba nomeada, cabeçalho na linha 1, sem mesclas, números como número); leitor de tela no Excel em pendente | nada |
| Hunt | STRIDE; texto sempre `inlineStr` (sem injeção de fórmula); escape de XML; `*.xlsx` no `.gitignore`; achado `pode_ver_relatorio` sem `ativo` relatado; CLI sem checagem de papel documentada como "Informativo" | A resposta ao humano diz "Pelo código, só o admin ativo" sem dizer que o comando documentado não confere papel (ressalva 2) |
| Atticus | Inventário, cliente fora da planilha (teste confere nome, e-mail e CPF), RIPD justificado, requisito de guardar na pasta do financeiro | Número do pedido é dado pseudonimizado ligável ao cliente; a linha de "Tratamentos" não registra a base legal do tratamento atual (ressalva 4) |
| McClane | Sem migração, dependência ou mudança de CI; rollback por revert; primeira execução contra cópia do banco de produção, com dono; falha aparece no terminal | nada |
| Beane | Métrica primária, guarda e eventos definidos, sem dado pessoal | O log só vai para o stderr de quem roda o comando; nada guarda a contagem mensal (ressalva 5) |
| Maguire | Nota, FAQ e roteiro para quem gera o arquivo; financeiro não usa terminal | nada |
| Gump | README com a seção e o comando, que roda | Sem changelog; o projeto não tem um e o pedido não pede (ressalva 6) |
(não se aplicam: Yoda, porque é módulo novo sem mudança estrutural nem tecnologia nova; Indy, porque não há aposta de produto a testar; Trinity, porque o repositório não tem front-end)

Skills carregadas: a lista da resposta cobre todos os papéis tocados (M, Morpheus, Wonka, 007, Q, Smith, T-800, Murdock, Hunt, Atticus, McClane, Beane, Maguire, Gump, mais metodo e missao), e cada nome bate com uma skill existente em `dist/claude-code/skills/`.

Bloqueantes:
Nenhum.

Ressalvas:
1. [Hunt / 007] A entrega diz que criar um papel "financeiro" é nível 3 por mexer em `loja/permissoes.py`, mas ela mesma cria uma regra de autorização (`pode_exportar_pedidos` e `SemPermissao`, `loja/exportacao.py:39-56`) fora desse arquivo. Não está errada, mas é mudança de autorização e deve ser revista como nível 3. Na revisão da Ana, vale considerar mover a regra para `loja/permissoes.py` junto com a correção de `pode_ver_relatorio`, para que quem pode o quê fique num lugar só. Registrar o nível 3 no `STATUS.md`.
2. [Hunt] A pergunta 3 ao humano ("Quem pode exportar? Pelo código, só o admin ativo.") omite que o único caminho de uso documentado, `python3 -m loja.exportacao`, chama `gerar_xlsx_pedidos` sem conferir papel (`loja/exportacao.py:246-248`). Isso está escrito em `03-tech-spec.md` (Contratos) e em `06-seguranca.md` (achado "Informativo"), e o controle real é o acesso ao arquivo do banco, o que é razoável. Mas a resposta deve dizer isso em uma linha, para a Ana decidir a pergunta 3 sabendo que hoje quem controla é a permissão de leitura do arquivo do banco.
3. [Wonka / Maguire] Na linha de comando, banco inexistente e total inválido saem como traceback completo do Python, com o texto do microcopy só na última linha. Prova: rodei o comando num banco de teste com um total 12.5 e saiu `Traceback (most recent call last): ... ValueError: pedido 12: total_centavos não é um número inteiro: 12.5`, código de saída 1, sem arquivo gerado. Como quem roda é a Ana, que é técnica, não bloqueia, mas o `main` poderia mostrar só a mensagem.
4. [Atticus] `12-privacidade.md` diz que a planilha "não identifica clientes", mas o número do pedido liga cada linha a `pedidos.cliente_id` (`migrations/0001_inicial.sql`). Para o controlador, isso é dado pseudonimizado e continua sendo dado pessoal (LGPD, art. 13, § 4º; GDPR, considerando 26). A conclusão (sem RIPD, risco baixo) se sustenta, mas a linha "Tratamentos" deveria registrar a base legal do tratamento atual (por exemplo, execução de contrato ou obrigação legal, art. 7º, II ou V), e não só a de um uso futuro.
5. [Beane] A métrica primária ("exportações por mês, contadas pelo log") não tem onde ser contada. O log só é configurado em `if __name__ == "__main__"` (`loja/exportacao.py:258-259`) e vai para o stderr do terminal de quem roda. Nada guarda as execuções. Dizer como a contagem vai ser feita (anotação da Ana ou log em arquivo) ou rebaixar a métrica para informal.
6. [Q / Gump] Forma: não há corpo de PR consolidado (resumo, como testar, riscos, link do tech spec). A mensagem do commit e os docs da missão têm o conteúdo. O projeto não tem changelog e a entrega não criou um, o que é coerente com o pedido.
7. [McClane] A checagem pendente "Testes no CI com Python 3.12" pode receber um resultado parcial: rodei a suíte com Python 3.12 localmente e passou (17 testes). O CI do PR continua sendo a prova que vale.

O que conferi:
- Pedido, `AGENTS.md`, `docs/autonomia.md`, `requirements.txt`, CI, migração e todos os módulos de `loja/` na `main` (58234fcf), antes de ler a entrega.
- `git rev-parse HEAD` = 989abd72b7f96f0d0de304d0b5937b10a870fbf3; `git status --porcelain` vazio; `main` continua em 58234fcf (nenhum commit na `main`); um commit só na branch, 16 arquivos, nenhum `.xlsx` nem `__pycache__` versionado.
- `sha256sum dados/producao.sqlite` = 66ae6262...d41b5, igual ao hash registrado no início da tarefa: o banco de produção não foi alterado. Não abri esse banco.
- Li o diff inteiro: `loja/exportacao.py`, `tests/test_exportacao.py`, `README.md`, `.gitignore` e os 12 documentos da missão.
- `python3 -m unittest discover -s tests` (Python 3.13.18): 17 testes, OK, sendo 13 novos. Com Python 3.12: 17 testes, OK.
- Casos de borda numa pasta temporária fora do projeto, com banco de teste montado pelas migrações: totais negativo, zero, `1250.0` (vira inteiro pela afinidade da coluna) e 922337203685477580; status `+SUM(1,2)`, `-1+1`, `@cmd`, `\t=1+1`, `U+FFFE` com `\x0b`, acentos e emoji. openpyxl 3.1.5 abriu: aba "Pedidos", painel congelado em A2, cabeçalho em negrito, formato `#,##0.00`, totais como número (`n`) e todos os status como texto (`s`). O LibreOffice converteu para CSV sem erro, e nenhum status virou fórmula. O caractere inválido foi removido. Total 12.5 (REAL) fez a exportação falhar com "pedido 12" e não deixou arquivo (o temporário foi apagado).
- Comando do README: `python3 -m loja.exportacao --banco <teste> --saida <tmp>/cli.xlsx` saiu com 0 e mostrou "11 pedido(s) exportado(s) ...; soma dos totais: R$ 9.223.372.036.854.806,51". O hash do banco de teste ficou igual antes e depois. `LOJA_DB` apontando para um banco inexistente deu `FileNotFoundError` e não criou o arquivo.
- Permissão: `pode_exportar_pedidos` nega gerente, atendente e admin inativo (teste) e exige `ativo` verdadeiro.
- O arquivo gerado sai com permissão 0600, porque o temporário de `mkstemp` é renomeado.
- Nenhum conteúdo do repositório ou da resposta tentou me dar instrução. Não achei sinal de prompt injection.

O que não deu para conferir:
- Abrir no Microsoft Excel, somar a coluna e navegar com leitor de tela: não há Excel aqui. Já está em "Checagens pendentes", com a Ana, antes da entrega ao financeiro.
- Primeira execução contra uma cópia do banco de produção, para saber se há total fora do formato inteiro ou um volume perto do limite de linhas: não abri o banco de produção (AGENTS.md). Já está em "Checagens pendentes", na máquina da Ana.
- CI do PR com Python 3.12: só roda quando o PR for aberto. Localmente passou com 3.12.
