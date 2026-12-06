#!/usr/bin/env python3
"""
Liga a foto ao perfume, para os do lote de 01/12 que entraram sem uma.

Tres deles nao tem pagina no Fragrantica (Lattafa Opulent Milano, Bidaya
Be Jealous e Bidaya Fluffy Pink), entao nao havia de onde baixar o frasco
e eles foram cadastrados sem foto. As fotos chegaram depois, a mao, e
vieram pro repositorio em static/perfume_photos/ com o nome que o sistema
espera. Falta so apontar o banco pra elas.

Rodar no PythonAnywhere:
    cd ~/poder-olfativo && python vincular_fotos_01dez.py --teste
    cd ~/poder-olfativo && python vincular_fotos_01dez.py

So mexe em perfume que esta SEM foto. Quem ja tem uma nao e tocado, mesmo
que exista outro arquivo com o nome dele no disco.
"""
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, 'estoque.db')
FOTOS = os.path.join(HERE, 'static', 'perfume_photos')

sys.path.insert(0, HERE)
from add_novas_etiquetas import canon, chave
from dados_etiquetas_01dez import PERFUMES, nome_foto

EXTENSOES = ('.jpg', '.jpeg', '.png', '.webp', '.avif')


def foto_no_disco(marca, nome, conc):
    base = os.path.splitext(nome_foto(marca, nome, conc))[0]
    for ext in EXTENSOES:
        if os.path.exists(os.path.join(FOTOS, base + ext)):
            return base + ext
    return None


def run(dry=False):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    if dry:
        print(">>> MODO TESTE: nada vai ser gravado no banco.\n")

    cur.execute("SELECT p.id, p.name, p.concentration, p.photo_filename, "
                "b.name AS marca FROM perfumes p LEFT JOIN brands b ON b.id=p.brand_id")
    banco = cur.fetchall()

    ligados, sem_arquivo, nao_achados = [], [], []
    ja_tinham = 0

    for _frag, casa, nome, conc, _gen, _est, _rev in PERFUMES:
        alvo_casa, alvo_nome, alvo_conc = canon(casa), chave(nome), chave(conc)
        achados = [r for r in banco
                   if canon(r['marca'] or '') == alvo_casa
                   and chave(r['name']) == alvo_nome]
        if len(achados) > 1:
            exatos = [r for r in achados
                      if chave(r['concentration'] or '') == alvo_conc]
            if exatos:
                achados = exatos
        if not achados:
            nao_achados.append(f"{casa} - {nome}")
            continue

        r = achados[0]
        if (r['photo_filename'] or '').strip():
            ja_tinham += 1
            continue

        arquivo = foto_no_disco(casa, nome, conc)
        if arquivo is None:
            sem_arquivo.append(f"{casa} - {nome}")
            continue

        ligados.append((r['id'], casa, nome, arquivo))
        if not dry:
            cur.execute("UPDATE perfumes SET photo_filename=? WHERE id=?",
                        (arquivo, r['id']))

    if dry:
        con.rollback()
    else:
        con.commit()
    con.close()

    print('=' * 62)
    print(f"na lista de 01/12   : {len(PERFUMES)}")
    print(f"ja tinham foto      : {ja_tinham}")
    print(f"{'seriam ligados' if dry else 'ligados agora'}       : {len(ligados)}")
    if sem_arquivo:
        print(f"sem arquivo no disco: {len(sem_arquivo)}")
    if nao_achados:
        print(f"nao achados no banco: {len(nao_achados)}")

    if ligados:
        print(f"\n{'SERIAM LIGADOS' if dry else 'LIGADOS'} ({len(ligados)}):")
        for pid, casa, nome, arquivo in ligados:
            print(f"  id {pid:>4}  {casa} - {nome}")
            print(f"            -> {arquivo}")

    if sem_arquivo:
        print(f"\nSEM ARQUIVO NO DISCO ({len(sem_arquivo)}):")
        print("  Estao sem foto no banco e nao ha arquivo com o nome esperado.")
        for s in sem_arquivo:
            print(f"  - {s}")

    if nao_achados:
        print(f"\nNAO ACHADOS NO BANCO ({len(nao_achados)}):")
        for s in nao_achados:
            print(f"  - {s}")

    if dry:
        print("\nNada gravado. Rode sem --teste para aplicar.")
    elif ligados:
        print("\nPronto. Nao precisa de Reload: a foto e lida do banco a cada visita.")


if __name__ == '__main__':
    run(dry='--teste' in sys.argv)
