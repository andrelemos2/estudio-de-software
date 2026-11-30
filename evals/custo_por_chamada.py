#!/usr/bin/env python3
"""Estima quanto custa uma chamada a um especialista e ao Ego, a partir das rodadas de evals.

  python3 evals/custo_por_chamada.py

Os evals guardam o custo da tarefa inteira (sessão principal mais os subagentes que ela chamou),
não o de cada agente. Para separar, este script ajusta, por mínimos quadrados:

  custo da tarefa = base (por caso e por quem conduz: Neo ou time)
                    + n_chamadas_a_especialistas x custo de uma chamada a especialista
                    + n_chamadas_ao_Ego          x custo de uma chamada ao Ego

A "base" absorve o trabalho da própria sessão principal em cada caso. A chamada ao Ego, aqui,
inclui o que ela provoca no fluxo (a correção depois de uma reprovação). O custo do Ego sozinho,
sem correção, foi medido direto em evals/avaliadores/ (braço "unico").

Os especialistas foram quase sempre chamados juntos, na mesma tarefa, então estes dados não
separam o custo de cada um: o número é a média de uma chamada a qualquer especialista.
Só usa a biblioteca padrão.
"""
import json, pathlib

RAIZ = pathlib.Path(__file__).resolve().parent / "resultados"
BRACOS = {"especialistas": "time", "especialistas-livre": "time", "neo": "neo"}


def resolver(A, b):
    """Resolve A x = b por eliminação de Gauss com pivô parcial."""
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c and M[c][c]:
                f = M[r][c] / M[c][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] if M[i][i] else 0.0 for i in range(n)]


def ajustar(res, campo):
    cols = sorted({(r["caso"], BRACOS[r["braco"]]) for r in res})
    X, y = [], []
    for r in res:
        sub = r["subagentes"]
        n_ego = sum(1 for s in sub if "ego-avaliador" in s)
        X.append([1.0 if (r["caso"], BRACOS[r["braco"]]) == c else 0.0 for c in cols] + [len(sub) - n_ego, n_ego])
        y.append(r[campo] or 0.0)
    k = len(X[0])
    XtX = [[sum(x[i] * x[j] for x in X) for j in range(k)] for i in range(k)]
    Xty = [sum(x[i] * v for x, v in zip(X, y)) for i in range(k)]
    if not any(x[-1] for x in X):  # sem chamadas ao Ego: tira a coluna
        XtX = [row[:-1] for row in XtX[:-1]]
        Xty = Xty[:-1]
        return resolver(XtX, Xty)[-1], None, X
    b = resolver(XtX, Xty)
    return b[-2], b[-1], X


def main():
    for modelo in ("sonnet", "haiku"):
        res = []
        for p in sorted(RAIZ.glob(f"*{modelo}*/execucoes/*/*/*/resultado.json")):
            r = json.loads(p.read_text())
            if r["braco"] in BRACOS and not r.get("erro"):
                res.append(r)
        esp, ego, X = ajustar(res, "custo_usd")
        esp_s, ego_s, _ = ajustar(res, "duracao_s")
        n_esp = int(sum(x[-2] for x in X))
        n_ego = int(sum(x[-1] for x in X))
        print(f"{modelo}: {len(res)} tarefas, {n_esp} chamadas a especialistas, {n_ego} ao Ego")
        print(f"  especialista, por chamada: US$ {esp:.3f}, {esp_s:.0f} s")
        if ego is not None:
            print(f"  Ego no fluxo (avaliação + correção que ela pede), por chamada: US$ {ego:.3f}, {ego_s:.0f} s")


if __name__ == "__main__":
    main()
