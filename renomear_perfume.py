#!/usr/bin/env python3
"""
Renomeia um perfume pelo id. Usado quando o cadastro automatico nao tem como
decidir sozinho e voce escolhe a mao.

Uso:
    python renomear_perfume.py 215 "Prada L'Homme"
    python renomear_perfume.py 215 "Prada L'Homme" --teste
    python renomear_perfume.py 215 "Prada L'Homme" --sim   (nao pergunta)

Mostra o nome atual e o novo e pede confirmacao antes de gravar. So mexe no
nome: concentracao, foto, frascos, preco e historico ficam como estao.
"""
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, 'estoque.db')


def main():
    args = [a for a in sys.argv[1:] if a not in ('--teste', '--sim')]
    dry = '--teste' in sys.argv
    sem_perguntar = '--sim' in sys.argv
    if len(args) < 2 or not args[0].isdigit():
        print(__doc__)
        return

    pid, novo = int(args[0]), args[1]

    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    cur.execute("SELECT p.id, p.name, p.concentration, b.name AS marca "
                "FROM perfumes p LEFT JOIN brands b ON b.id=p.brand_id "
                "WHERE p.id=?", (pid,))
    p = cur.fetchone()
    if p is None:
        print(f"nao existe perfume com id {pid}.")
        return

    print(f"  marca       : {p['marca']}")
    print(f"  nome atual  : {p['name']!r}  ({p['concentration']})")
    print(f"  nome novo   : {novo!r}")

    if p['name'] == novo:
        print("\nJa esta com esse nome. Nada a fazer.")
        return

    # avisa se a marca ja tem outro perfume com o nome de destino
    cur.execute("SELECT id FROM perfumes WHERE brand_id=(SELECT brand_id FROM "
                "perfumes WHERE id=?) AND name=? AND id<>?", (pid, novo, pid))
    choque = cur.fetchall()
    if choque:
        print(f"\nATENCAO: a marca ja tem outro perfume chamado {novo!r} "
              f"(id {', '.join(str(r['id']) for r in choque)}).")

    if dry:
        print("\nMODO TESTE: nada gravado.")
        return

    if not sem_perguntar:
        resposta = input("\nConfirma? (s/N) ").strip().lower()
        if resposta != 's':
            print("Cancelado. Nada gravado.")
            return

    cur.execute("UPDATE perfumes SET name=? WHERE id=?", (novo, pid))
    con.commit()
    con.close()
    print(f"Pronto: id {pid} agora se chama {novo!r}.")


if __name__ == '__main__':
    main()
