#!/usr/bin/env python3
"""
Lista os perfumes de uma casa, como estao gravados no banco.

Serve pra conferir, antes de cadastrar, se um perfume que o script deu como
novo ja nao existe ali escrito de outro jeito.

Uso:
    python conferir_casa.py Prada
    python conferir_casa.py armani
"""
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, 'estoque.db')


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    termo = ' '.join(sys.argv[1:])

    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    cur.execute("SELECT id, name FROM brands WHERE name LIKE ? ORDER BY name",
                ('%' + termo + '%',))
    marcas = cur.fetchall()
    if not marcas:
        print(f"nenhuma marca com '{termo}' no nome.")
        return

    # a coluna batch pode nao existir ainda num banco antigo
    cols = {r[1] for r in cur.execute("PRAGMA table_info(perfumes)")}
    campo_lote = ', batch' if 'batch' in cols else ''

    for m in marcas:
        cur.execute(f"SELECT id, name, concentration, active{campo_lote} "
                    f"FROM perfumes WHERE brand_id=? ORDER BY name", (m['id'],))
        perfumes = cur.fetchall()
        print(f"\n=== marca {m['id']}: {m['name']}  ({len(perfumes)} perfume(s)) ===")
        for p in perfumes:
            inativo = '' if p['active'] else '  [INATIVO]'
            lote = f"  lote={p['batch']}" if (campo_lote and p['batch']) else ''
            print(f"  {p['id']:>4}  {p['name']!r}  ({p['concentration']}){lote}{inativo}")

    con.close()


if __name__ == '__main__':
    main()
