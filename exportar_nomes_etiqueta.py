#!/usr/bin/env python3
"""
Lista os nomes que mais exigem espaco na etiqueta, pra conferir o desenho
novo contra o catalogo inteiro e nao so contra um lote.

Rodar no PythonAnywhere:
    cd ~/poder-olfativo && python exportar_nomes_etiqueta.py

Nao mexe em nada: so le e imprime.

Por que os mais compridos bastam: na etiqueta todo nome usa a mesma fonte
e a mesma caixa. Se o nome mais largo cabe, qualquer nome mais estreito
tambem cabe. O mesmo vale pra marca, que vive no rodape. Entao conferir os
extremos cobre o catalogo todo — nao e amostra, e o pior caso.

A largura nao e so contagem de letra ('WWW' e bem mais largo que 'iii'),
entao o peso abaixo aproxima a largura real da Bodoni Moda e da Jost. A
conferencia de verdade e feita no navegador; isto aqui so escolhe quem vale
a pena olhar.
"""
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, 'estoque.db')

QUANTOS = 60   # nomes de perfume
QUANTAS = 25   # marcas

# largura relativa grosseira por caractere (1,0 = letra minuscula media)
LARGO = set('MWQGOD@%&')
MEDIO = set('ABCEFHKNPRSUVXYZ0123456789mw')
ESTREITO = set("iljtfr.,;:'| ")


def largura(texto):
    t = 0.0
    for c in texto:
        if c in LARGO:
            t += 1.55
        elif c in MEDIO:
            t += 1.25
        elif c in ESTREITO:
            t += 0.45
        elif c.isupper():
            t += 1.35
        else:
            t += 1.0
    return t


def run():
    if not os.path.exists(DB):
        sys.exit(f"nao achei o banco em {DB}")
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    cur.execute("SELECT p.name, p.concentration, b.name AS marca "
                "FROM perfumes p LEFT JOIN brands b ON b.id = p.brand_id "
                "WHERE COALESCE(p.active, 1) = 1")
    linhas = cur.fetchall()
    con.close()

    nomes = sorted({r['name'] for r in linhas if r['name']},
                   key=largura, reverse=True)[:QUANTOS]
    # a marca vai pro rodape em CAIXA ALTA, que e mais larga
    marcas = sorted({(r['marca'] or '').upper() for r in linhas if r['marca']},
                    key=largura, reverse=True)[:QUANTAS]
    # cada marca precisa de um perfume junto pra montar a etiqueta de teste
    de_quem = {}
    for r in linhas:
        casa = (r['marca'] or '').upper()
        if casa and casa not in de_quem:
            de_quem[casa] = r['name']

    print(f"# perfumes ativos no sistema: {len(linhas)}")
    print(f"# marcas distintas: {len(set((r['marca'] or '') for r in linhas))}")
    print()
    print("### COPIE DAQUI PRA BAIXO ###")
    print("PIORES = [")
    for n in nomes:
        casa = next((r['marca'] for r in linhas if r['name'] == n), '')
        print(f'  ({casa!r}, {n!r}),')
    for m in marcas:
        print(f'  ({m!r}, {de_quem[m]!r}),')
    print("]")
    print("### COPIE ATE AQUI ###")


if __name__ == '__main__':
    run()
