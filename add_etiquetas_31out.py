"""
Cadastra o lote "Novas Etiquetas 31/10/2026" (17 perfumes), com foto, frasco
padrao de 100ml/R$100 e preco por ml calculado.

Reaproveita as funcoes de add_novas_etiquetas.py (resolucao de marca por
apelido, migracao da coluna batch, calculo de preco), entao a protecao contra
marca e perfume duplicados e a mesma ja validada no lote anterior.

Na pagina de Etiquetas aparece um botao proprio com essa data, separado do
lote anterior.

Rodar no PythonAnywhere:
    cd ~/poder-olfativo && python add_etiquetas_31out.py --teste   # so mostra
    cd ~/poder-olfativo && python add_etiquetas_31out.py           # grava
"""
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, 'estoque.db')
FOTOS = os.path.join(HERE, 'static', 'perfume_photos')

sys.path.insert(0, HERE)
from add_novas_etiquetas import migrar, preco_por_ml, resolver_marca, chave
from dados_etiquetas_31out import PERFUMES, LOTE, nome_foto


def run(dry=False):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    if dry:
        print(">>> MODO TESTE: nada vai ser gravado no banco.\n")

    migrar(cur)
    ppm = preco_por_ml(cur)
    print(f"lote: {LOTE}")
    print(f"preco por ml do frasco padrao: R$ {ppm:.4f}\n")

    add = skip = sem_foto = 0
    marcas_novas, avisos, pulados, faltou_foto = [], [], [], []

    for frag_id, marca, nome, conc, genero, estilo, _revisar in PERFUMES:
        brand_id = resolver_marca(cur, marca, marcas_novas, avisos, dry)

        if brand_id != -1:
            cur.execute("SELECT name, concentration FROM perfumes WHERE brand_id=?", (brand_id,))
            ja_tem = {(chave(r['name']), chave(r['concentration'])) for r in cur.fetchall()}
            if (chave(nome), chave(conc)) in ja_tem:
                skip += 1
                pulados.append(f"{marca} - {nome} ({conc})")
                continue

        foto = nome_foto(marca, nome, conc)
        if not os.path.exists(os.path.join(FOTOS, foto)):
            faltou_foto.append(f"{marca} - {nome}")
            foto = None
            sem_foto += 1

        add += 1
        if dry:
            continue

        cur.execute(
            "INSERT INTO perfumes (brand_id, name, concentration, gender, style, "
            "photo_filename, batch) VALUES (?,?,?,?,?,?,?)",
            (brand_id, nome, conc, genero, estilo, foto, LOTE))
        pid = cur.lastrowid

        cur.execute(
            "INSERT INTO bottles (perfume_id, volume_ml, cost_price, remaining_ml, notes) "
            "VALUES (?,100,100,100,'Frasco padrao')", (pid,))
        cur.execute("UPDATE perfumes SET price_per_ml=? WHERE id=?", (ppm, pid))

    if dry:
        con.rollback()
    else:
        con.commit()
    con.close()

    print('=' * 56)
    print(f"{'seriam adicionados' if dry else 'adicionados'} : {add}")
    print(f"ja existiam : {skip}")
    print(f"sem foto    : {sem_foto}")

    if marcas_novas:
        unicas = sorted(set(marcas_novas))
        print(f"\nmarcas {'que seriam criadas' if dry else 'criadas'} ({len(unicas)}):")
        print('  ' + ', '.join(unicas))
    if avisos:
        unicos = list(dict.fromkeys(avisos))
        print(f"\nconferir ({len(unicos)}):")
        for a in unicos:
            print(f"  - {a}")
    if pulados:
        print(f"\nja existiam, nao duplicados ({len(pulados)}):")
        for p in pulados:
            print(f"  - {p}")
    if faltou_foto:
        print(f"\nsem foto ({len(faltou_foto)}):")
        for f in faltou_foto:
            print(f"  - {f}")

    if dry:
        print("\nNada gravado. Rode sem --teste para aplicar.")
    else:
        print(f"\nTodos marcados como lote '{LOTE}'.")
        print("Na pagina Etiquetas vai aparecer um botao com essa data.")


if __name__ == '__main__':
    run(dry='--teste' in sys.argv)
