# Política de autonomia: <projeto>
Dono: humano responsável pelo projeto. Proposta por: Yoda e McClane. Aceita em: AAAA-MM-DD (como ADR)

Esta política diz quanto de revisão humana cada mudança precisa, pelo risco dela. Ela troca "o humano aprova tudo" por "o humano aprova a regra uma vez, e a evidência decide cada PR".

Enquanto esta política não for aceita pelo humano e configurada na plataforma (proteção de branch, checagens obrigatórias, CODEOWNERS), o nível é só registro: todo merge continua com o humano. Nenhum agente aperta o botão de merge em nenhum nível. Quando o merge é automático, quem faz é a plataforma, depois das checagens obrigatórias que o humano configurou.

## Níveis de risco
| Nível | O que entra | Quem decide o merge | Evidência mínima |
|---|---|---|---|
| 0 | Documentação, testes novos, refatoração sem mudança de comportamento, lint e formatação | a plataforma, depois das checagens obrigatórias | CI verde e avaliação do Ego APROVADA ou APROVADA COM RESSALVAS no commit que vai entrar |
| 1 | Mudança de comportamento atrás de uma feature flag desligada | a plataforma, depois das checagens obrigatórias | o do nível 0, mais o teste que prova que a flag desligada não muda nada |
| 2 | Mudança visível para o usuário e reversível | a plataforma, com lançamento gradual (canary) e volta atrás automática | o do nível 1, mais o plano de deploy do McClane com o critério de volta atrás e o que monitorar |
| 3 | Porta de mão única: o que não dá para desfazer só revertendo o commit | sempre o humano | revisão humana, além de toda a evidência dos níveis abaixo |

Ressalva do Ego não segura o merge: ela fica registrada no PR para ser tratada depois. O que segura é REPROVADA, nível acima do liberado ou avaliação feita em outro commit.

## Sempre nível 3 (caminhos protegidos)
Mudança que toca qualquer item abaixo é nível 3, seja qual for o tamanho dela.
- Migração de banco de dados, apagar ou reescrever dados, mudança de formato de dado guardado.
- Autenticação, autorização, permissões, segredos e configuração de credenciais.
- Pagamento, dinheiro e cobrança.
- Dado pessoal ou sensível: coletar, guardar, compartilhar ou mudar quem acessa.
- Texto legal, termos de uso e política de privacidade.
- Dependência nova ou troca de versão maior de uma dependência.
- CI, proteção de branch, CODEOWNERS e esta própria política.
- Arquivos de instrução dos agentes (`AGENTS.md`, `CLAUDE.md`, `.claude/`, `.cursor/`, `.codex/`, `.github/agents/`, `.agents/`).
- Infraestrutura de produção e qualquer coisa que mande mensagem para fora.
- Caminhos específicos deste projeto: <liste aqui>

## Quem classifica
- O Ego classifica cada entrega no parecer dele, com o motivo em uma linha. Quem fez a tarefa não escolhe o próprio nível.
- Na dúvida entre dois níveis, vale o mais alto.
- PR que mistura níveis fica com o nível mais alto entre as partes.
- O humano pode subir o nível de qualquer PR. Só o humano desce.

## Como um tipo de mudança ganha autonomia
Um tipo de mudança (por exemplo, "teste novo" ou "texto de tela atrás de flag") começa no nível que a tabela dá e só passa para um nível menos rígido quando:
- teve ao menos 50 PRs com merge naquele nível;
- no máximo 2% deles foram revertidos em até 7 dias depois do merge;
- nenhum deles causou incidente.

A mudança de nível é proposta pela revisão da manhã com os números e vale só depois que o humano aceita, como atualização desta política.

## Como um tipo de mudança perde autonomia
- Um revert em até 7 dias ou um incidente causado por um PR devolve aquele tipo de mudança ao nível de cima até a revisão da manhã ligar o erro a uma regra ou a um teste novo.
- Avaliação do Ego feita num commit diferente do que entrou não vale: o PR volta a precisar de humano.

## Onde a regra vive
A regra que vale é a da plataforma, não a deste arquivo. Registre aqui o que está configurado e quando foi conferido.
| Regra | Onde está configurada | Conferida em |
|---|---|---|
| Checagens obrigatórias antes do merge | <proteção de branch> | AAAA-MM-DD |
| Caminhos protegidos pedem revisão humana | <CODEOWNERS ou regra equivalente> | AAAA-MM-DD |
| Merge automático só para os níveis liberados | <regra de merge automático> | AAAA-MM-DD |
| Volta atrás automática no nível 2 | <ferramenta de deploy> | AAAA-MM-DD |

## Números que mantêm a política honesta
Ficam na seção "Métricas do estúdio" do `STATUS.md` de cada missão e no registro de reverts da revisão da manhã.
