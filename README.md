# Trabalho 2 — Engenharia de Requisitos (ICSE30, UTFPR)

Requisitos de um sistema de **gestão de clínica veterinária**: elicitação, análise, especificação, verificação e validação, com protótipo e apresentações.

- **Grupo 2:** Eduardo Vinicius Dias, Pedro Eugênio Marin do Nascimento e Renan Oliveira
- **Grupo avaliador:** Grupo 5
- **Enunciado:** `enunciado_trabalho2.pdf`

## Estrutura

```
main.tex, config/, secoes/   Relatório (entrega principal)
apresentacao/                 Apresentações: validação (5 slides) e final (10 min)
imagens/                      Telas do protótipo em tamanho cheio
simulacao/                    Respostas simuladas ao questionário (LLMs + personas)
aulas/                        Material das aulas
```

## Relatório

`main.tex` monta o PDF a partir de uma seção por arquivo em `secoes/`:

| Arquivo | Conteúdo |
|---|---|
| `01-integrantes` | Integrantes do grupo |
| `02-produto` | Descrição do produto |
| `03-quadro-elicitacao` | Técnicas de elicitação e stakeholders |
| `04-instrumentos` | Questionário e roteiro do benchmarking |
| `05-dados-brutos` | Respostas simuladas e dados do benchmarking |
| `06-analise` | Necessidades, conflitos e priorização |
| `07-especificacao` | RF, RNF e matriz de rastreabilidade |
| `08-verificacao` | Revisão e validação dos requisitos |
| `09-ferramentas` | Uso de IA e demais ferramentas |
| `referencias` | Referências |

Compilar (da raiz): `tectonic main.tex`, ou enviar a pasta ao Overleaf.

## Apresentações

Ver `apresentacao/README.md`. Resumo:

- `apresentacao/validacao/`: os 5 slides enviados ao Grupo 5 (não recompilar o PDF, ele é a versão enviada).
- `apresentacao/final/`: apresentação final de até 10 minutos, no modelo da UTFPR.
- `apresentacao/modelo-utfpr/`: modelo original, só como referência.

## Simulação de respostas

O questionário foi enviado a um grupo de veterinários e **não teve resposta**. Para não deixar a elicitação sem dados, ele foi respondido por modelos de linguagem no papel de 5 personas (veterinária, recepção, gestão, desenvolvimento e tutor): 40 execuções, 35 válidas. Essas respostas são sempre identificadas como **simuladas** no relatório e nunca apresentadas como respostas reais.

```
simulacao/
  personas/            Uma persona por arquivo (persona-system-prompt.txt é o modelo e é ignorado)
  questionario.json    As 11 perguntas do formulário
  scripts/
    simular_questionario.py   Roda o questionário nas personas via API (Gemini, Ollama etc.)
    converter_subagentes.py   Junta as respostas dos subagentes Claude ao CSV/JSONL
    marcar_validas.py         Recalcula as colunas `valida` e `motivo` do CSV
  saida/
    respostas.csv             Uma linha por resposta, com `valida`
    respostas_brutas.jsonl    Saída bruta de cada execução
    claude*/                  JSON original de cada subagente Claude
```

Exemplo (da raiz; o simulador pula execuções já gravadas):

```
export GEMINI_API_KEY=...
uv run --with openai python simulacao/scripts/simular_questionario.py --so gemini --runs 2
python3 simulacao/scripts/marcar_validas.py
```
