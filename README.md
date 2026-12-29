# Arrow |> un compilatore per un linguaggio con pipeline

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
- Ogni issue ha un'etichetta **parte A**, **parte B** o **insieme**. Le due parti toccano sezioni diverse degli stessi file:

| | Parte A: funzioni e istruzioni | Parte B: espressioni |
|---|---|---|
| `grammar.lark` | sezioni FUNZIONI e ISTRUZIONI | sezioni ESPRESSIONI e TOKEN |
| `ast_nodes.py` | programma e istruzioni | espressioni |
| `parser.py` | funzioni, tipi, istruzioni, `elseif` | espressioni, pipeline |
| `semantic.py` | scope, funzioni, `main`, istruzioni | espressioni, chiamate |
| `codegen.py` | variabili, `return`, `if`, `while`, `print` | operatori, `if` espressione, chiamate |
| `tests/test_arrow.py` | programmi validi | programmi errati |

**A ogni fase ci scambiamo le parti**, così tutti e due lavoriamo su istruzioni ed espressioni e conosciamo ogni file:

| Fase | Parte A | Parte B |
|---|---|---|
| 3 Grammatica | Sxlvo | grandemassone |
| 4-6 Parser e AST | grandemassone | Sxlvo |
| 7 Semantica | Sxlvo | grandemassone |
| 8 Codegen | grandemassone | Sxlvo |
| 9-10 Test | Sxlvo | grandemassone |
| 11-12 Documentazione | grandemassone | Sxlvo |

Così, nella stessa fase, lavoriamo in parallelo su parti diverse dei file e `git pull` unisce le modifiche da solo. Si passa alla fase successiva quando sono chiuse tutte le issue della milestone. Prima di passare alla fase successiva ognuno rilegge la parte dell'altro e prova a spiegarla.
- A ogni push GitHub Actions esegue i test (`.github/workflows/test.yml`).

## Regola di lavoro

Fino alla fase 7 il codice lo abbiamo scritto noi, con l'IA che spiegava, preparava lo scheletro e rivedeva. Dal 29/12 l'IA scrive anche le parti che mancano; noi le studiamo a progetto finito.
L'uso dell'IA è registrato in [`arrow/docs/registro_ia.md`](arrow/docs/registro_ia.md) (richiesto per l'esame).
