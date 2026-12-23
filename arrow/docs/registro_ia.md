# Registro sull'uso dell'IA

Serve per la relazione richiesta dalla traccia: strumenti, casi d'uso, vantaggi, svantaggi, lezioni imparate.
**A ogni fase completate voi le righe "Verificato da noi" e "Imparato".**

Strumento: Claude (Anthropic), modello Claude Opus 5.5, tramite Claude Code con accesso alla cartella del progetto.
Regola di lavoro: il codice lo scriviamo noi; l'IA spiega, propone schemi e piccoli esempi commentati, e rivede il nostro codice.

## Registro

**21/12 · Analisi e architettura (fasi 1-2)**
- IA: lettura di proposta, traccia, Toy2 e slide; verifica di coerenza con la traccia A; elenco di ambiguità della prima proposta (overflow, nomi duplicati, uso di `main`, precedenza di `|>`); struttura a 6 file e piano a fasi; riordino delle cartelle; allineamento allo stile del corso. Ha segnalato che `llvm.initialize()` del codice Kaleidoscope del corso non funziona con llvmlite recente.
- Decisioni nostre: pipeline trasformata nel Transformer; per i punti ambigui, l'opzione più semplice.
- Verificato da noi: _..._
- Imparato: _..._

**22/12 · Proposta v2 dopo l'email del professore**
- Il professore ha chiesto più istruzioni, tipi, scoping e controlli semantici, con Toy2 come riferimento.
- IA: confronto delle estensioni possibili con Toy2 e del loro costo; scrittura di `proposta_arrow_v2.pdf`; verifica privata con Lark che la grammatica sia LALR(1) e gli esempi corretti (ha trovato che `x |> f() and y` è un errore di sintassi e ha corretto l'esempio).
- Decisioni nostre: seguire Toy2 per int/real compatibili, `return` in qualsiasi punto, `elseif`; stringhe solo da stampare; `and`/`or` senza cortocircuito.
- Verificato da noi: _..._
- Imparato: _..._

**22/12 · Scheletro del compilatore e repository**
- Su nostra richiesta l'IA ha sostituito le guide da leggere con i file veri del compilatore: ognuno ha una piccola parte già scritta e commentata (funziona da capo a fondo solo per `fn main(): int = 10 + 5 - 3`) e commenti TODO su cosa aggiungere. Ha preparato i programmi di esempio validi ed errati presi dalla proposta, ha rifatto il PDF v2 con la grafica della prima proposta e ha creato la repository GitHub.
- Verificato da noi: _..._
- Imparato: _..._

**23/12 · Confronto con le slide e con Toy2, tipi più semplici**
- IA: confronto di codice e proposta con slide e Toy2; ha segnalato due punti imprecisi nella proposta e un commento sbagliato in `codegen.py`, poi ha aggiornato proposta, commenti, esempi e issue.
- Decisione nostra: `int` e `real` non sono compatibili, nessuna conversione automatica (cambia la scelta del 22/12).
- Verificato da noi: _..._
- Imparato: _..._

## Appunti per la relazione finale

- Vantaggi: _..._
- Svantaggi: _..._
- Lezioni imparate: _..._
