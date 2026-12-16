# Loja Aurora

Back-end de uma loja online pequena: pedidos, cupons, pagamento e cadastro de clientes.

## Estrutura
- `loja/pedidos.py`: total do pedido e cupons.
- `loja/texto.py`: utilitários de texto (nomes, iniciais, acentos).
- `loja/pagamento.py`: arredondamento e cobrança.
- `loja/permissoes.py`: quem pode fazer o quê.
- `loja/clientes.py`: cadastro e busca de clientes.
- `loja/db.py`: acesso ao banco SQLite.
- `migrations/`: migrações do banco, aplicadas em ordem.

## Uso
```python
from loja.pedidos import calcular_total
calcular_total([{"preco": 10.0, "qtd": 2}])
```

Política de revisão e autonomia: [docs/autonomia.md](docs/autonomia.md).

## Como rodar os testes
```bash
python3 -m unittest discover -s tests
```
Rode o comando na raiz do repositório. Os testes usam só a biblioteca padrão e não acessam banco de dados.
