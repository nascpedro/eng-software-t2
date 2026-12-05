# Apresentações

| Pasta | O que é | Arquivo principal |
|---|---|---|
| `validacao/` | Apresentação curta (5 slides) enviada ao Grupo 5 para validação. **Não recompile o PDF**: ele é a versão que foi enviada. | `apresentacao.tex` / `apresentacao.pdf` |
| `final/` | Apresentação final (até 10 minutos, 13 slides), no modelo da UTFPR, sem referências ao PPGCA. | `main.tex` / `main.pdf` |
| `modelo-utfpr/` | Modelo original de apresentações da UTFPR Curitiba (if-beamer), sem alterações. Só referência. | `main.tex` |

## Compilar

```
cd apresentacao/final && tectonic main.tex
```

A pasta `final/` é autocontida (classe `if-beamer.cls` e `figuras/`), então pode ser enviada inteira ao Overleaf.
Na cópia da classe, o pacote `minted` está desativado porque exige `-shell-escape` e não é usado.

## Imagens

- `../imagens/`: telas do protótipo em tamanho cheio (para o relatório).
- `validacao/recortes/` e `final/figuras/`: as mesmas telas recortadas (sem o menu lateral e o espaço vazio).
