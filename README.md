# Arrow |> un compilatore per un linguaggio con pipeline

Progetto d'esame di Ingegneria dei Linguaggi di Programmazione (Università di Salerno, Prof. G. Costagliola), traccia A.
Salvatore Lepore, Salvador Davide Passarelli.

Arrow è un piccolo linguaggio imperativo con l'operatore pipeline `|>` (ispirato a Gleam): `x |> f(a)` vale `f(x, a)`.
Il compilatore è scritto in Python, usa Lark per l'analisi sintattica e llvmlite per generare LLVM IR.

**Specifica del linguaggio:** [`specifiche/proposta_arrow_v2.pdf`](specifiche/proposta_arrow_v2.pdf) (la prima versione, `proposta_arrow_v1.pdf`, è solo storico).

## Come si usa

Serve Python 3.10 o successivo.

```
cd arrow
pip install -r requirements.txt                    # lark, llvmlite
python arrowc.py examples/valid/completo.arrow     # compila ed esegue
python -m unittest discover tests -v               # esegue i test
```

`arrowc.py` salva il codice LLVM IR in un file `.ll` accanto al sorgente, esegue `main` e mostra il valore restituito.
Se il programma è sbagliato stampa un errore di sintassi o semantico, con la riga.

## Un esempio

```
fn lower(x: int, y: int): int = if x < y then x else y
fn scale(x: int, k: int): int = x * k

fn main(): int {
    let result: int = (7 + 5) |> lower(10) |> scale(3);    # scale(lower(7 + 5, 10), 3)
    print(result);
    return result;
}
```

Stampa `30`, poi `main ha restituito 30`.

Il linguaggio ha i tipi `int`, `real`, `bool` e `string`, le istruzioni `let`, assegnazione, `if`/`elseif`/`else`, `while`, `print` e `return`, e l'`if` come espressione.
Altri programmi, corretti ed errati, sono in `arrow/examples/valid` e `arrow/examples/invalid`.

## Struttura

```
testo .arrow → parser.py → AST → semantic.py → AST con i tipi → codegen.py → LLVM IR → JIT
```

| File in `arrow/` | Cosa fa |
|---|---|
| `grammar.lark` | token e regole, con le precedenze |
| `ast_nodes.py` | i nodi dell'AST |
| `parser.py` | dal testo all'AST, con Lark e un Transformer |
| `semantic.py` | controllo degli scope e dei tipi |
| `codegen.py` | dall'AST a LLVM IR |
| `arrowc.py` | esegue le fasi in ordine, salva il `.ll`, esegue `main` con il JIT |
| `prova_grammatica.py` | stampa l'albero di Lark, per provare la grammatica |
| `tests/test_arrow.py` | test sui programmi corretti ed errati |

## Scelte principali

- **Pipeline ed `elseif` spariscono nel parser:** `|>` diventa una chiamata ed `elseif` un `if` annidato, quindi analisi semantica e codegen non li conoscono.
- **Grammatica LALR(1):** una regola per ogni livello di precedenza, senza ambiguità.
- **Una sola visita semantica:** una funzione è visibile solo dopo la sua definizione, quindi non c'è ricorsione.
- **Scope a blocchi:** una pila di dizionari, uno per ogni blocco `{ }`. I parametri sono di sola lettura.
- **Nessuna conversione automatica:** `int` e `real` non si mescolano.
- **Variabili in memoria:** ogni variabile ha una `alloca`, si legge con `load` e si scrive con `store`. Solo l'`if` espressione usa `phi`.
- **`and` e `or` senza cortocircuito:** si valutano sempre entrambi gli operandi.

## Uso dell'IA

Fino alla fase 7 (analisi semantica) il codice lo abbiamo scritto quasi tutto noi, con l'IA che spiegava, preparava lo scheletro e rivedeva.
Dal 29/12 l'IA ha scritto le parti che mancavano. Il dettaglio è in [`arrow/docs/registro_ia.md`](arrow/docs/registro_ia.md).
