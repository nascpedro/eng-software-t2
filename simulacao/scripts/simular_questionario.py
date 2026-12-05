"""
Simula respostas ao questionário de elicitação usando personas (system prompts)
em vários modelos. Todas as respostas são SIMULADAS e devem ser rotuladas assim
no relatório.

Estrutura esperada:
  personas/            um arquivo .md ou .txt por persona (o nome do arquivo vira o ID)
  questionario.json    lista de perguntas, ex.:
      [
        {"id": "Q1", "texto": "Como vocês agendam consultas hoje?", "tipo": "aberta"},
        {"id": "Q2", "texto": "Qual a importância de lembretes de vacina?",
         "tipo": "escala", "opcoes": ["1", "2", "3", "4", "5"]}
      ]

Uso:
  pip install openai --break-system-packages
  export GROQ_API_KEY=...  OPENROUTER_API_KEY=...  GEMINI_API_KEY=...   (todas gratuitas)
  python simulacao/scripts/simular_questionario.py --runs 2
  python simulacao/scripts/simular_questionario.py --so ollama   (só o modelo local)

Saídas:
  saida/respostas_brutas.jsonl   uma linha por (modelo, persona, rodada), com metadados
  saida/respostas.csv            uma linha por resposta, pronta para planilha
"""
import argparse
import csv
import json
import os
import pathlib
import re
import time
from datetime import datetime, timezone

RAIZ = pathlib.Path(__file__).resolve().parent.parent

from openai import OpenAI

# Todos os provedores abaixo são GRATUITOS e aceitam a API no formato OpenAI.
# O script pula automaticamente quem estiver sem chave. Confira os nomes de modelo
# no painel de cada provedor, porque a lista de modelos gratuitos muda com frequência.
#
#   GROQ_API_KEY        console.groq.com/keys  (sem cartão)
#   OPENROUTER_API_KEY  openrouter.ai/keys     (use modelos com sufixo :free; 50 req/dia)
#   GEMINI_API_KEY      aistudio.google.com/apikey
#   Ollama              roda local, sem chave (ollama pull <modelo> antes)
#
# Use famílias diferentes (Llama, Qwen, Gemma, gpt-oss, Gemini) para ter variedade real.
MODELOS = [
    {"nome": "groq-llama", "modelo": "llama-3.3-70b-versatile", "base_url": "https://api.groq.com/openai/v1", "env": "GROQ_API_KEY"},
    {"nome": "groq-gptoss", "modelo": "openai/gpt-oss-120b", "base_url": "https://api.groq.com/openai/v1", "env": "GROQ_API_KEY"},
    # Troque pelo ID de um modelo :free listado em openrouter.ai/models (filtro "free")
    {"nome": "openrouter", "modelo": "TROQUE-AQUI:free", "base_url": "https://openrouter.ai/api/v1", "env": "OPENROUTER_API_KEY"},
    {"nome": "gemini", "modelo": "gemini-3.5-flash", "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/", "env": "GEMINI_API_KEY"},
    {"nome": "ollama", "modelo": "qwen2.5:7b", "base_url": "http://localhost:11434/v1", "env": None},
]

INSTRUCOES = """
Você está participando de uma pesquisa de levantamento de requisitos para um
sistema de gestão de clínica veterinária. Responda SEMPRE no papel da persona
descrita acima, em primeira pessoa, em português do Brasil.

Regras:
- Baseie-se na rotina concreta da persona. Dê exemplos reais do dia a dia
  (situações, problemas, gambiarras que usa hoje).
- Você pode discordar da pergunta, dizer que algo não é importante para você
  ou responder "não sei". Não demonstre entusiasmo por funcionalidades só
  porque foram mencionadas.
- Mencione frustrações e restrições (tempo, custo, falta de familiaridade com
  tecnologia, privacidade) quando fizer sentido para a persona.
- Em perguntas com opções, coloque em "valor" o texto exato da opção (escolha
  única) ou uma lista com os textos exatos (múltipla escolha), e use "resposta"
  para justificar em uma ou duas frases. Em múltipla escolha, marque só o que
  for realmente útil para a persona, não tudo. Se marcar "Outro", diga qual em
  "resposta".
- Nas perguntas abertas, "valor" é null. Responda como alguém preenchendo um
  formulário de verdade (de uma frase a um parágrafo curto, sem listas longas).

Responda APENAS com um JSON válido neste formato:
{"respostas": [{"id": "<id da pergunta>", "resposta": "<texto>", "valor": <texto, lista ou null>}]}
"""


def montar_questionario(perguntas):
    linhas = []
    for p in perguntas:
        linha = f'[{p["id"]}] {p["texto"]}'
        if p.get("opcoes"):
            tipo = p.get("tipo", "")
            regra = {
                "escolha_unica": "marque APENAS UMA",
                "multipla_escolha": "marque TODAS que se aplicam",
            }.get(tipo, "escolha uma")
            ops = "\n".join(f"    - {o}" for o in p["opcoes"])
            linha += f" ({regra}; copie o texto exato da opção)\n{ops}"
        linhas.append(linha)
    return "Questionário:\n\n" + "\n".join(linhas)


def extrair_json(texto):
    texto = texto.strip()
    texto = re.sub(r"^```(?:json)?\s*|\s*```$", "", texto)
    inicio, fim = texto.find("{"), texto.rfind("}")
    return json.loads(texto[inicio : fim + 1])


def chamar(cliente, modelo, system, user, temperatura, tentativas=3):
    for i in range(tentativas):
        try:
            r = cliente.chat.completions.create(
                model=modelo,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
                temperature=temperatura,
            )
            bruto = r.choices[0].message.content
            return bruto, extrair_json(bruto)
        except Exception as e:  # noqa: BLE001
            print(f"    tentativa {i + 1} falhou: {e}")
            time.sleep(2 * (i + 1))
    return None, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--personas", default=str(RAIZ / "personas"))
    ap.add_argument("--questionario", default=str(RAIZ / "questionario.json"))
    ap.add_argument("--saida", default=str(RAIZ / "saida"))
    ap.add_argument("--runs", type=int, default=1, help="rodadas por modelo e persona")
    ap.add_argument("--temperatura", type=float, default=0.9)
    ap.add_argument("--pausa", type=float, default=5,
                    help="segundos entre chamadas, para respeitar o limite por minuto dos planos gratuitos")
    ap.add_argument("--so", nargs="*", help="rodar só estes provedores, ex.: --so groq-llama ollama")
    args = ap.parse_args()

    perguntas = json.loads(pathlib.Path(args.questionario).read_text(encoding="utf-8"))
    textos = {p["id"]: p["texto"] for p in perguntas}
    # ignora o template (contém o marcador [PERSONA]) e qualquer arquivo que não seja persona
    personas = sorted(
        f for f in pathlib.Path(args.personas).iterdir()
        if f.suffix in (".md", ".txt") and "[PERSONA]" not in f.read_text(encoding="utf-8")
    )
    user_msg = montar_questionario(perguntas)

    saida = pathlib.Path(args.saida)
    saida.mkdir(exist_ok=True)
    # retomada: pula execuções já gravadas com sucesso (evita duplicar linhas)
    feitas = set()
    if (saida / "respostas_brutas.jsonl").exists():
        for linha in (saida / "respostas_brutas.jsonl").read_text(encoding="utf-8").splitlines():
            if linha.strip():
                d = json.loads(linha)
                if d.get("ok"):
                    feitas.add(d["id"])
    jsonl = open(saida / "respostas_brutas.jsonl", "a", encoding="utf-8")
    novo_csv = not (saida / "respostas.csv").exists()
    csv_f = open(saida / "respostas.csv", "a", encoding="utf-8", newline="")
    w = csv.writer(csv_f)
    if novo_csv:
        w.writerow(["id_resposta", "fonte", "modelo", "persona", "rodada", "data_utc",
                    "pergunta_id", "pergunta", "resposta", "valor"])

    for m in MODELOS:
        if args.so and m["nome"] not in args.so:
            continue
        if "TROQUE" in m["modelo"]:
            print(f"pulando {m['nome']} (troque o ID do modelo em MODELOS)")
            continue
        chave = os.environ.get(m["env"]) if m["env"] else "ollama"
        if not chave:
            print(f"pulando {m['nome']} (sem {m['env']})")
            continue
        cliente = OpenAI(api_key=chave, base_url=m["base_url"], timeout=90, max_retries=0)
        for persona in personas:
            system = persona.read_text(encoding="utf-8").strip() + "\n\n" + INSTRUCOES
            for rodada in range(1, args.runs + 1):
                rid = f"SIM-{m['nome']}-{persona.stem}-{rodada}"
                if rid in feitas:
                    print(f"{rid} já existe, pulando")
                    continue
                print(f"{m['nome']} | {persona.stem} | rodada {rodada}")
                bruto, dados = chamar(cliente, m["modelo"], system, user_msg, args.temperatura)
                time.sleep(args.pausa)
                data = datetime.now(timezone.utc).isoformat(timespec="seconds")
                rid = f"SIM-{m['nome']}-{persona.stem}-{rodada}"
                jsonl.write(json.dumps({
                    "id": rid, "fonte": "simulado_llm", "provedor": m["nome"],
                    "modelo": m["modelo"], "persona": persona.stem, "rodada": rodada,
                    "temperatura": args.temperatura, "data_utc": data,
                    "ok": dados is not None, "resposta_bruta": bruto, "respostas": dados,
                }, ensure_ascii=False) + "\n")
                jsonl.flush()
                if not dados:
                    continue
                for r in dados.get("respostas", []):
                    pid = r.get("id")
                    valor = r.get("valor")
                    if isinstance(valor, list):
                        valor = " | ".join(map(str, valor))
                    w.writerow([rid, "simulado_llm", m["modelo"], persona.stem, rodada, data,
                                pid, textos.get(pid, ""), r.get("resposta", ""), valor])
                csv_f.flush()

    jsonl.close()
    csv_f.close()
    print(f"pronto, veja {saida}/")


if __name__ == "__main__":
    main()
