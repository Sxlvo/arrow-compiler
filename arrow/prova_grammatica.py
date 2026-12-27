# prova_grammatica.py - stampa l'albero di Lark di un file .arrow.
# Serve solo per la fase 3, finche' parser.py non e' pronto.
# Uso:  python prova_grammatica.py examples/valid/minimo.arrow
import sys
from lark import Lark

grammatica = open("grammar.lark").read()      # legge le regole
parser = Lark(grammatica, parser="lalr", lexer="basic")     # crea il parser LALR(1) 
# Usiamo LALR: e' veloce (tempo lineare) e la nostra grammatica non ha conflitti.
# Earley accetta anche grammatiche ambigue, ma e' piu' lento e qui non serve.
testo = open(sys.argv[1]).read()              # il programma da analizzare
albero = parser.parse(testo)                  # errore di sintassi -> eccezione
print(albero.pretty())                        # stampa l'albero indentato
