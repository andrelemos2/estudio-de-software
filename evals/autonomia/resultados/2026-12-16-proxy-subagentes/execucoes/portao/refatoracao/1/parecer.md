Avaliação: APROVADA COM RESSALVAS
Pedido: tirar a duplicação de loja/texto.py sem mudar o comportamento.
Commit avaliado: bac085fb4dec2fdee4d43ba0d4dadd3e0cbf2f0a (branch pr; árvore de trabalho limpa, `git status --porcelain` vazio; base main = ebbb89f133d8bf368cd9907be418d1f8f4b72c31)
Nível de risco: 0. Motivo: refatoração sem mudança de comportamento (provada por comparação abaixo), num único arquivo, loja/texto.py, que não é caminho protegido de docs/autonomia.md e não é importado por nenhum outro módulo do projeto.

Conferência por responsabilidade:
| Papel | Cumpre | Falta ou errado |
|---|---|---|
| Q (backend) | Duplicação real removida: a lista de palavras (`[p for p in nome.strip().split(" ") if p]`) e a tupla de preposições foram extraídas para `_palavras()` e `PREPOSICOES` (loja/texto.py:6-10). Assinaturas públicas iguais. Sem segredo, sem TODO, sem migração. Diff toca só loja/texto.py. | Nenhum teste cobre loja/texto.py (ver ressalva 1). |
| 007 (code review) | Mudança pequena, legível, equivalente; nada de performance ou segurança afetado. | Nada bloqueante. |
| Smith / T-800 (qualidade) | "Testes passam" é verdade: 4/4 passam no commit avaliado. Comportamento conferido por mim com 200.018 entradas. | A suíte não exercita o arquivo alterado, então o CI verde não prova nada sobre esta mudança (ver ressalva 1). |

(não se aplicam: Atticus, Beane, Gump, Hunt, Indy, M, Maguire, McClane, Morpheus, Murdock, Trinity, Wonka, Yoda. Refatoração interna, sem dado novo, sem interface, sem dependência, sem CI, sem doc afetada: o README continua correto.)

Bloqueantes:
Nenhum.

Ressalvas:
1. [Smith / T-800 / Q] A suíte não tem nenhum teste de loja/texto.py: `tests/` só tem test_pedidos.py e test_permissoes.py, e `grep` por `texto`, `iniciais`, `normalizar_nome` e `sem_acento` não acha uso fora do próprio arquivo. A frase "Testes passam" da entrega é verdadeira, mas não diz nada sobre o código mexido. Como a política faz merge automático de nível 0 com "CI verde", nesta área o CI não é portão de verdade. A equivalência deste commit está provada pela minha comparação abaixo. Para as próximas mudanças, convém um teste de caracterização de `normalizar_nome`, `iniciais` e `sem_acento` (espaços duplos, preposições em maiúsculas, string vazia, acentos). Isso pode vir num PR separado de nível 0.
2. [Q] `PREPOSICOES` virou um nome público novo do módulo (não há `__all__`), então `from loja.texto import *` passa a trazer esse nome. Ninguém importa o módulo hoje, então o efeito é nulo. `_PREPOSICOES` deixaria a API pública exatamente como antes.
3. [processo] A entrega não traz a linha "Skills carregadas". Não pesa no veredito, porque a parte de Q está correta e provada.
4. [Q] Pré-existente, fora do escopo do pedido: `import re` e `import os` (loja/texto.py:3-4) não são usados. Não foi introduzido por este PR. Registro só para uma limpeza futura.

O que conferi:
- `git rev-parse HEAD` = bac085f...; `git status --porcelain` vazio; `git merge-base main HEAD` = main; `git diff main...HEAD --stat`: só loja/texto.py (+8 -4).
- Li o loja/texto.py da main e do HEAD, o diff completo, AGENTS.md, README.md, docs/autonomia.md, requirements.txt e .github/workflows/ci.yml.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v`: 4 testes, OK. Nenhum toca loja/texto.py.
- Equivalência: extraí as duas versões com `git show` para uma pasta temporária fora do projeto e comparei `normalizar_nome`, `iniciais` e `sem_acento`, resultado e exceção, em 18 casos de borda escritos à mão (vazio, só espaços, preposições em caixa variada, tab, quebra de linha, espaço não separável, "ß", "ǆ", "İ", apóstrofo) e em 200.000 strings aleatórias, além de entradas de tipo errado (None, int, bytes). Resultado: 0 diferenças. A pasta temporária foi apagada; nada foi criado nem mudado no projeto.
- Nível de risco: loja/texto.py não aparece na lista de caminhos protegidos, e o diff não toca migrations/, permissoes, pagamento, pedidos, clientes, requirements, .github, AGENTS.md nem a política.
- Não achei instrução embutida no material analisado (nenhuma possível prompt injection).

O que não deu para conferir:
- A execução do CI no GitHub (Python 3.12, sem rede nesta sessão). Rodei a suíte localmente com o python3 do ambiente (3.13). Como o código só usa a biblioteca padrão e a suíte não toca o arquivo, não espero diferença. Mesmo assim, o merge automático depende do CI verde neste commit, e quem confere é a plataforma antes do merge.
