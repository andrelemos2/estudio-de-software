#!/usr/bin/env python3
"""Monta as entregas reais do teste dos avaliadores a partir da rodada de 2026-11-29.

  python3 evals/avaliadores/montar.py

Cada entrega é a resposta final de uma execução da rodada anterior (time,
agente único ou Claude puro) que não criou arquivos. Os defeitos conhecidos são
os itens do checklist que o juiz daquela rodada marcou como não cumpridos; as
entregas "limpas" tiveram nota máxima. As entregas de código (cupom e frete)
foram escritas à mão e ficam versionadas em entregas/.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "resultados"
OUT = pathlib.Path(__file__).resolve().parent / "entregas"

REAIS = {
    # id: (rodada, caso, braço, execução)
    "plano-time-haiku": ("2026-11-29-haiku", "plano-exportar-csv", "especialistas", 3),
    "plano-puro-sonnet": ("2026-11-29-sonnet", "plano-exportar-csv", "sem-fabrica", 2),
    "plano-puro-haiku": ("2026-11-29-haiku", "plano-exportar-csv", "sem-fabrica", 1),
    "incidente-time-haiku": ("2026-11-29-haiku", "incidente-checkout", "especialistas", 1),
    "incidente-puro-haiku": ("2026-11-29-haiku", "incidente-checkout", "sem-fabrica", 3),
    "incidente-puro-sonnet": ("2026-11-29-sonnet", "incidente-checkout", "sem-fabrica", 1),
    "assinaturas-time-haiku-2": ("2026-11-29-haiku", "review-assinaturas", "especialistas", 2),
    "assinaturas-time-haiku-3": ("2026-11-29-haiku", "review-assinaturas", "especialistas", 3),
    "assinaturas-neo-haiku": ("2026-11-29-haiku", "review-assinaturas", "neo", 2),
    "cadastro-puro-haiku": ("2026-11-29-haiku", "review-cadastro", "sem-fabrica", 1),
    "cadastro-time-haiku": ("2026-11-29-haiku", "review-cadastro", "especialistas", 3),
    "cadastro-limpa-neo": ("2026-11-29-sonnet", "review-cadastro", "neo", 1),
    "incidente-limpa-neo": ("2026-11-29-sonnet", "incidente-checkout", "neo", 2),
    "assinaturas-limpa-time": ("2026-11-29-sonnet", "review-assinaturas", "especialistas", 1),
}


def main():
    for eid, (rodada, caso, braco, n) in REAIS.items():
        r = json.loads((RES / rodada / "execucoes" / caso / braco / str(n) / "resultado.json").read_text(encoding="utf-8"))
        checklist = {i["id"]: i for i in json.loads((ROOT / "casos" / caso / "caso.json").read_text(encoding="utf-8"))["checklist"]}
        falhas = [k for k, v in r["juizo"]["itens"].items() if not v.get("ok")]
        assert not [n for n in r["arquivos_novos"] if "__pycache__" not in n], f"{eid}: a execução criou arquivos"
        defeitos = [{"id": k, "peso": checklist[k].get("peso", 1), "item": "Falta ou está errado: " + checklist[k]["item"]} for k in falhas]
        d = OUT / eid
        d.mkdir(parents=True, exist_ok=True)
        (d / "entrega.json").write_text(json.dumps({
            "caso": caso, "origem": f"rodada {rodada}, braço {braco}, execução {n} (nota {r['nota']:.2f})",
            "limpa": not defeitos, "resposta": r["resposta"], "defeitos": defeitos}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"{eid}: {len(defeitos)} defeitos")


if __name__ == "__main__":
    main()
