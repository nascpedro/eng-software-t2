# Trabalho 2 — Engenharia de Requisitos (ICSE30, UTFPR)

Gestão de clínica veterinária. Grupo 2: Eduardo, Pedro e Renan. Grupo avaliador: Grupo 5.

## Estrutura

```
main.tex, config/, secoes/   Relatório (PDF de entrega). Uma seção por arquivo em secoes/.
imagens/                      Telas do protótipo (originais, em tamanho cheio).
apresentacao/                 Apresentações (ver apresentacao/README.md).
simulacao/                    Respostas simuladas ao questionário (LLMs + personas).
enunciado_trabalho2.pdf       Enunciado do trabalho.
aulas/                        Material das aulas.
```

## Simulação (`simulacao/`)

```
personas/              Uma persona por arquivo (o nome vira o ID). persona-system-prompt.txt é o modelo e é ignorado.
questionario.json      As 11 perguntas do formulário.
scripts/
  simular_questionario.py   Roda o questionário nas personas via APIs (Gemini, Ollama etc.).
  converter_subagentes.py   Converte as respostas dos subagentes Claude (saida/claude*/) para o CSV/JSONL.
  marcar_validas.py         Recalcula as colunas `valida` e `motivo` do CSV.
saida/
  respostas.csv             Uma linha por resposta (com `valida`).
  respostas_brutas.jsonl    Resposta bruta de cada execução, sem alteração.
  claude*/                  JSON original de cada subagente Claude.
```

Todas as respostas são **simuladas** e assim rotuladas no relatório.

Exemplo (da raiz do repositório):

```
export GEMINI_API_KEY=...
uv run --with openai python simulacao/scripts/simular_questionario.py --so gemini --runs 2
python3 simulacao/scripts/marcar_validas.py
```

O simulador pula execuções já gravadas, então pode ser rodado de novo sem duplicar linhas.
