"""
OPCIONAL. Encurta o nome do "Emporio Armani Stronger With You Intensely",
cadastrado no lote anterior.

Por que: a etiqueta ja imprime a marca (ARMANI) no topo, entao repetir
"Emporio Armani" no nome deixa o texto com 42 caracteres. Nessa largura ele
ocupa 4 linhas e empurra a linha do "ML: ____" para fora da etiqueta de
45,7x25mm. Com o nome curto sobram 23,8px de folga em vez de 2,3px.

So mexe nesse registro; a foto continua a mesma.

    python corrigir_nome_armani.py --teste   # so mostra
    python corrigir_nome_armani.py           # aplica
"""
import os
import sqlite3
import sys

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'estoque.db')

DE = 'Emporio Armani Stronger With You Intensely'
PARA = 'Stronger With You Intensely'


def run(dry=False):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    cur.execute("SELECT p.id, p.name, b.name bn FROM perfumes p "
                "LEFT JOIN brands b ON b.id=p.brand_id WHERE p.name=?", (DE,))
    linhas = cur.fetchall()

    if not linhas:
        print(f"Nao encontrei nenhum perfume chamado '{DE}'. Nada a fazer.")
        con.close()
        return

    for r in linhas:
        print(f"{'[teste] ' if dry else ''}{r['bn']}: '{r['name']}' -> '{PARA}'")
        if not dry:
            cur.execute("UPDATE perfumes SET name=? WHERE id=?", (PARA, r['id']))

    if dry:
        con.rollback()
        print("\nNada gravado. Rode sem --teste para aplicar.")
    else:
        con.commit()
        print(f"\n{len(linhas)} registro(s) atualizado(s). A foto nao mudou.")
    con.close()


if __name__ == '__main__':
    run(dry='--teste' in sys.argv)
