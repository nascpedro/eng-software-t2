"""Acrescenta a coluna `valida` (sim/nao) e `motivo` em saida/respostas.csv.
Execução inválida: Q9 sem opção marcada, ou 3+ respostas abertas vazias/curtas (<15 caracteres).
Idempotente: pode rodar de novo."""
import csv, json, pathlib, collections
RAIZ = pathlib.Path(__file__).resolve().parent.parent
q = {p["id"]: p for p in json.loads((RAIZ / "src/questionario.json").read_text(encoding="utf-8"))}
caminho = RAIZ / "saida/respostas.csv"
rows = list(csv.DictReader(open(caminho, encoding="utf-8")))
motivos = collections.defaultdict(list)
for r in rows:
    p = q[r["pergunta_id"]]
    if p["tipo"] == "multipla_escolha" and not r["valor"].strip():
        motivos[r["id_resposta"]].append("Q9 vazia")
    elif not p.get("opcoes") and len(r["resposta"].strip()) < 15:
        motivos[r["id_resposta"]].append("aberta curta")
def invalida(m): return "Q9 vazia" in m or m.count("aberta curta") >= 3
for r in rows:
    m = motivos.get(r["id_resposta"], [])
    r["valida"] = "nao" if invalida(m) else "sim"
    r["motivo"] = "; ".join(sorted(set(m))) if invalida(m) else ""
campos = [c for c in rows[0].keys() if c not in ("valida", "motivo")] + ["valida", "motivo"]
with open(caminho, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=campos); w.writeheader(); w.writerows(rows)
inv = sorted({r["id_resposta"] for r in rows if r["valida"] == "nao"})
tot = len({r["id_resposta"] for r in rows})
print(f"{tot - len(inv)} válidas, {len(inv)} inválidas:", *inv, sep="\n  ")
