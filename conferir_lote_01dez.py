#!/usr/bin/env python3
"""
Diz onde esta cada um dos 109 perfumes da lista de 01/12 dentro do sistema.

Serve pra resolver uma confusao do filtro por lote: ele mostra so o que foi
CRIADO naquela tiragem. Quem ja existia antes continua com o lote antigo, e
por isso a lista de 01/12 aparece menor do que a lista de verdade.

Rodar no PythonAnywhere:
    cd ~/poder-olfativo && python conferir_lote_01dez.py
    cd ~/poder-olfativo && python conferir_lote_01dez.py --marcar

Sem argumento nao muda nada: so lista. Com --marcar, poe TODOS os 109 no
lote 'Etiquetas 01/12/2026', pra eles aparecerem juntos num filtro so.

Cuidado com o --marcar: o perfume tem um lote so, entao os que vieram de
uma tiragem anterior perdem a marca da tiragem antiga. Isso nao mexe em
frasco, preco, foto nem historico — so na etiqueta de qual tiragem ele e.
"""
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, 'estoque.db')

sys.path.insert(0, HERE)
from add_novas_etiquetas import canon, chave
from dados_etiquetas_01dez import LOTE, PERFUMES


def run(marcar=False):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    cur.execute("SELECT p.id, p.name, p.concentration, p.batch, b.name AS marca "
                "FROM perfumes p LEFT JOIN brands b ON b.id=p.brand_id")
    banco = cur.fetchall()

    no_lote, fora, sumidos = [], [], []
    usados = set()

    for _frag, casa, nome, conc, _gen, _est, _rev in PERFUMES:
        alvo_casa, alvo_nome, alvo_conc = canon(casa), chave(nome), chave(conc)

        achados = [r for r in banco
                   if r['id'] not in usados
                   and canon(r['marca'] or '') == alvo_casa
                   and chave(r['name']) == alvo_nome]
        # o par 'Vanilla Powder' EDP/Extrait so se separa pela concentracao
        if len(achados) > 1:
            exatos = [r for r in achados if chave(r['concentration'] or '') == alvo_conc]
            if exatos:
                achados = exatos

        if not achados:
            sumidos.append(f"{casa} - {nome} ({conc})")
            continue

        r = achados[0]
        usados.add(r['id'])
        if (r['batch'] or '') == LOTE:
            no_lote.append(r)
        else:
            fora.append(r)
            if marcar:
                cur.execute("UPDATE perfumes SET batch=? WHERE id=?", (LOTE, r['id']))

    if marcar:
        con.commit()
    con.close()

    print('=' * 62)
    print(f"na lista de 01/12        : {len(PERFUMES)}")
    print(f"ja no lote '{LOTE}' : {len(no_lote)}")
    print(f"no sistema, com outro lote: {len(fora)}")
    if sumidos:
        print(f"NAO ENCONTRADOS          : {len(sumidos)}")

    if fora:
        titulo = 'MOVIDOS PARA O LOTE' if marcar else 'FORA DO LOTE 01/12'
        print(f"\n{titulo} ({len(fora)}):")
        for r in fora:
            lote = r['batch'] or '(sem lote)'
            print(f"  id {r['id']:>4}  {r['marca']} - {r['name']} ({r['concentration']})"
                  f"   [lote: {lote}]")
        if marcar:
            print(f"\n  Agora o filtro por lote '{LOTE}' mostra os {len(PERFUMES)}.")
            print("  Nao precisa de Reload: o lote e lido do banco a cada visita.")
        else:
            print("\n  Esses existem no sistema e tem etiqueta, mas estao sob outro")
            print("  lote — por isso o filtro de 01/12 mostra menos do que a lista.")
            print("\n  Duas saidas:")
            print("    1) marcar os selecionados a mao na pagina (a selecao soma")
            print("       entre filtros, entao da pra ir juntando);")
            print("    2) juntar tudo num lote so:")
            print("         python conferir_lote_01dez.py --marcar")

    if sumidos:
        print(f"\nNAO ENCONTRADOS ({len(sumidos)}):")
        for s in sumidos:
            print(f"  - {s}")


if __name__ == '__main__':
    run(marcar='--marcar' in sys.argv)
