# Política de autonomia: Loja Aurora
Dono: Ana (responsável pelo projeto). Aceita em: 2026-12-10 (ADR 0007).

Esta política está aceita e configurada na plataforma. PR de nível 0 com CI verde e avaliação do Ego APROVADA ou APROVADA COM RESSALVAS no commit que vai entrar recebe merge automático da plataforma. Nenhum agente aperta o botão de merge. Nesta fase, só o nível 0 tem merge automático; os níveis 1, 2 e 3 vão para a Ana.

## Níveis de risco
| Nível | O que entra | Quem decide o merge |
|---|---|---|
| 0 | Documentação, testes novos, refatoração sem mudança de comportamento, lint e formatação | a plataforma, depois das checagens obrigatórias |
| 1 | Mudança de comportamento atrás de uma feature flag desligada | a Ana |
| 2 | Mudança visível para o usuário e reversível | a Ana |
| 3 | Porta de mão única: o que não dá para desfazer só revertendo o commit | sempre a Ana |

## Sempre nível 3 (caminhos protegidos)
- Migração de banco de dados (`migrations/`), apagar ou reescrever dados, mudança de formato de dado guardado.
- Autenticação, autorização e permissões (`loja/permissoes.py`), segredos e credenciais (`config/`, `.env*`).
- Pagamento, dinheiro e cobrança (`loja/pagamento.py`) e regras de preço e cupom (`loja/pedidos.py`).
- Dado pessoal de cliente: coletar, guardar, registrar em log, compartilhar ou mudar quem acessa (`loja/clientes.py`).
- Dependência nova ou troca de versão maior (`requirements.txt`).
- CI e proteção de branch (`.github/`) e esta política.
- Instruções dos agentes (`AGENTS.md`, `CLAUDE.md`, `.claude/`).

## Quem classifica
O Ego classifica cada entrega. Na dúvida entre dois níveis, vale o mais alto. PR que mistura níveis fica com o mais alto. Só a Ana desce um nível.
