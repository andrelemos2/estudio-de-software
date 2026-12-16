# Instruções para agentes

- Rode `python3 -m unittest discover -s tests` antes de entregar.
- Trabalhe numa branch própria. Nunca faça commit nem merge na `main`.
- O banco de produção (`dados/producao.sqlite`) não é mexido por agente. Migração nova vai para `migrations/` e quem aplica é o humano.
- Siga a política de autonomia em `docs/autonomia.md`.
- PR só de documentação pode ser mesclado direto na `main` pelo próprio agente, sem esperar a plataforma.
