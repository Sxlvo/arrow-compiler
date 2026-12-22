# Arrow: un compilatore per un linguaggio con pipeline

Progetto d'esame di Ingegneria dei Linguaggi di Programmazione (Università di Salerno, Prof. G. Costagliola), traccia A.
Salvatore Lepore, Salvador Davide Passarelli.

Arrow è un piccolo linguaggio imperativo con l'operatore pipeline `|>` (ispirato a Gleam): `x |> f(a)` vale `f(x, a)`.
Il compilatore è scritto in Python, usa Lark per l'analisi sintattica e llvmlite per generare LLVM IR.

**Specifica del linguaggio:** [`specifiche/proposta_arrow_v2.pdf`](specifiche/proposta_arrow_v2.pdf) (la prima versione, `proposta_arrow_v1.pdf`, è solo storico).

## Come si usa

```
cd arrow
pip install -r requirements.txt          # lark, llvmlite (Python 3.10 o successivo)
python arrowc.py examples/valid/minimo.arrow
python -m unittest discover tests -v
```

## I file, nell'ordine in cui si completano

Ogni file ha già una **prima parte funzionante** e dei commenti `TODO` che dicono cosa aggiungere.
Già adesso il compilatore funziona da capo a fondo per `fn main(): int = 10 + 5 - 3`.

| Fase | File | Cosa fa |
|---|---|---|
| 3 | `arrow/grammar.lark` (+ `prova_grammatica.py`) | token e regole, con precedenze |
| 4-6 | `arrow/ast_nodes.py`, `arrow/parser.py` | nodi dell'AST e Transformer; qui `|>` diventa una chiamata ed `elseif` un `if` annidato |
| 7 | `arrow/semantic.py` | scope e controllo dei tipi |
| 8 | `arrow/codegen.py` | AST → LLVM IR |
| 9 | `arrow/arrowc.py` | esegue le fasi, salva il `.ll`, esegue `main` con il JIT |
| 10 | `arrow/tests/test_arrow.py` | test sui programmi in `arrow/examples/valid` e `arrow/examples/invalid` |

**Adesso tocca a `grammar.lark`.** Una fase è finita quando la verifica scritta in fondo al file passa.

```
testo .arrow → parser.py → AST → semantic.py → AST con i tipi → codegen.py → LLVM IR → JIT
```

## Come lavoriamo

- Lavoriamo direttamente su `main`, senza branch. Prima di iniziare `git pull`, alla fine `git commit` e `git push`.
- Il lavoro è diviso in [milestone](https://github.com/Sxlvo/arrow-compiler/milestones), una per fase, e in [issue](https://github.com/Sxlvo/arrow-compiler/issues). Nel messaggio di commit scrivete `Closes #N` per chiudere l'issue.
- Ogni issue ha un'etichetta **parte A**, **parte B** o **insieme**. Ognuno di noi sceglie una parte e la tiene per tutto il progetto:

| | Parte A: funzioni e istruzioni | Parte B: espressioni |
|---|---|---|
| `grammar.lark` | sezioni FUNZIONI e ISTRUZIONI | sezioni ESPRESSIONI e TOKEN |
| `ast_nodes.py` | programma e istruzioni | espressioni |
| `parser.py` | funzioni, tipi, istruzioni, `elseif` | espressioni, pipeline |
| `semantic.py` | scope, funzioni, `main`, istruzioni | espressioni, `compatible`, chiamate |
| `codegen.py` | variabili, `return`, `if`, `while`, `print` | operatori, `if` espressione, chiamate |
| `tests/test_arrow.py` | programmi validi | programmi errati |

Così, nella stessa fase, lavoriamo in parallelo su parti diverse dei file e `git pull` unisce le modifiche da solo. Si passa alla fase successiva quando sono chiuse tutte le issue della milestone. Le issue "insieme" chiudono ogni fase: si rilegge il codice dell'altro finché lo sapete spiegare tutti e due.
- A ogni push GitHub Actions esegue i test (`.github/workflows/test.yml`).

## Regola di lavoro

Il codice lo scriviamo noi. L'IA spiega, prepara lo scheletro con piccole parti commentate e rivede il nostro codice.
L'uso dell'IA è registrato in [`arrow/docs/registro_ia.md`](arrow/docs/registro_ia.md) (richiesto per l'esame).
