"""Converte saida/claude/<persona>-<rodada>.json (respostas simuladas por subagentes Claude)
para o mesmo formato do simular_questionario.py (respostas.csv e respostas_brutas.jsonl)."""
import csv, json, pathlib
from datetime import datetime, timezone

RAIZ = pathlib.Path(__file__).resolve().parent.parent
perguntas = json.loads((RAIZ / "src/questionario.json").read_text(encoding="utf-8"))
info = {p["id"]: p for p in perguntas}
Q1_ESPERADA = {"veterinario": 0, "funcionario": 1, "gestor": 2, "dev": 3, "tutor": 4}
# pasta em saida/  ->  (provedor no ID, descrição do modelo)
FONTES = {
    "claude": ("claude-subagente", "claude-sonnet (subagente Claude Code)"),
    "claude-haiku": ("claude-haiku", "claude-haiku (subagente Claude Code)"),
    "claude-opus": ("claude-opus", "claude-opus (subagente Claude Code)"),
}
saida = RAIZ / "saida"
csv_p, jsonl_p = saida / "respostas.csv", saida / "respostas_brutas.jsonl"
novo = not csv_p.exists()
problemas = []
ja = set()
if jsonl_p.exists():
    ja = {json.loads(l)["id"] for l in jsonl_p.read_text(encoding="utf-8").splitlines() if l.strip()}
with open(csv_p, "a", encoding="utf-8", newline="") as cf, open(jsonl_p, "a", encoding="utf-8") as jf:
    w = csv.writer(cf)
    if novo:
        w.writerow(["id_resposta","fonte","modelo","persona","rodada","data_utc","pergunta_id","pergunta","resposta","valor"])
    arquivos = [(d, f) for d in FONTES for f in sorted((saida / d).glob("*.json"))]
    for d, f in arquivos:
        PROVEDOR, MODELO = FONTES[d]
        persona, rodada = f.stem.rsplit("-", 1)
        rid = f"SIM-{PROVEDOR}-{persona}-{rodada}"
        if rid in ja:
            continue
        dados = json.loads(f.read_text(encoding="utf-8"))
        ids = [r["id"] for r in dados["respostas"]]
        if ids != [p["id"] for p in perguntas]:
            problemas.append(f"{rid}: ids {ids}")
        for r in dados["respostas"]:
            p, v = info[r["id"]], r.get("valor")
            ops = p.get("opcoes")
            if ops and v is not None:
                for x in (v if isinstance(v, list) else [v]):
                    if x not in ops:
                        problemas.append(f"{rid} {r['id']}: opção inválida {x!r}")
            if r["id"] == "Q1" and v != ops[Q1_ESPERADA[persona]]:
                problemas.append(f"{rid} Q1: {v!r}")
        data = datetime.fromtimestamp(f.stat().st_mtime, timezone.utc).isoformat(timespec="seconds")
        jf.write(json.dumps({"id": rid, "fonte": "simulado_llm", "provedor": PROVEDOR, "modelo": MODELO,
            "persona": persona, "rodada": int(rodada), "temperatura": None, "data_utc": data,
            "ok": True, "resposta_bruta": f.read_text(encoding="utf-8"), "respostas": dados}, ensure_ascii=False) + "\n")
        for r in dados["respostas"]:
            v = r.get("valor")
            if isinstance(v, list): v = " | ".join(v)
            w.writerow([rid, "simulado_llm", MODELO, persona, rodada, data, r["id"], info[r["id"]]["texto"], r.get("resposta", ""), v])
print("problemas:", problemas or "nenhum")
