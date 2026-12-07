#!/usr/bin/env python3
"""
Cadastra os dois Khadlaj da linha Shiyaaka mandados em 06/12/2026.

    https://www.fragrantica.com.br/perfume/Khadlaj-Perfumes/Shiyaaka-Snow-119252.html
    https://www.fragrantica.com.br/perfume/Khadlaj-Perfumes/Shiyaaka-Sky-137096.html

Rodar no PythonAnywhere:
    cd ~/poder-olfativo && python add_shiyaaka_06dez.py --teste
    cd ~/poder-olfativo && python add_shiyaaka_06dez.py

Pode rodar duas vezes sem medo: o que ja esta cadastrado e pulado.

As fotos ja vem no repositorio, baixadas no Mac do CDN do Fragrantica
(o PythonAnywhere gratuito nao alcanca o fimgs.net), junto com a versao de
fundo creme em static/perfume_photos_arco/, que e a que a etiqueta usa.

Concentracao: nenhum dos dois frascos imprime a concentracao na foto. O
Fragrantica classifica o Sky como Colonia (EDC) e nao diz nada do Snow, que
entra no padrao da linha (EDP). Os dois ficam marcados pra conferencia —
olhe a caixa antes de mandar pra grafica:
    python relatorio_revisao.py
"""
import os
import sqlite3
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(AQUI, 'estoque.db')
FOTOS = os.path.join(AQUI, 'static', 'perfume_photos')

sys.path.insert(0, AQUI)
from add_novas_etiquetas import preco_por_ml, resolver_marca

LOTE = 'Etiquetas 06/12/2026'

# (marca, nome, concentracao, genero, estilo, ano, arquivo da foto)
PERFUMES = [
    ("Khadlaj", "Shiyaaka Snow", "EDP", "Unissex",   "Árabe", 2025,
     "Shiyaaka Snow Khadlaj.jpg"),
    ("Khadlaj", "Shiyaaka Sky",  "EDC", "Masculino", "Árabe", 2026,
     "Shiyaaka Sky Khadlaj.jpg"),
]


def run(dry=False):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    if dry:
        print(">>> MODO TESTE: nada vai ser gravado no banco.\n")

    ppm = preco_por_ml(cur)
    avisos, criadas = [], []
    add = pulou = 0

    for marca, nome, conc, genero, estilo, ano, foto in PERFUMES:
        brand_id = resolver_marca(cur, marca, criadas, avisos, dry)
        # no modo teste resolver_marca devolve -1 em vez de criar a marca
        if brand_id < 0:
            print(f"+ {marca} — {nome} ({conc})  [marca nova]")
            add += 1
            continue

        ja = cur.execute(
            "SELECT id, name FROM perfumes WHERE brand_id=? "
            "AND LOWER(name)=LOWER(?)", (brand_id, nome)).fetchone()
        if ja:
            print(f"= {marca} — {nome}: ja existe (id={ja['id']})")
            pulou += 1
            continue

        if not os.path.exists(os.path.join(FOTOS, foto)):
            print(f"! {marca} — {nome}: foto '{foto}' nao esta no repositorio")
            foto = None

        print(f"+ {marca} — {nome} ({conc}, {genero}, {ano})")
        add += 1
        if dry:
            continue

        cur.execute(
            "INSERT INTO perfumes (brand_id, name, concentration, gender, "
            "style, year, photo_filename, batch) VALUES (?,?,?,?,?,?,?,?)",
            (brand_id, nome, conc, genero, estilo, ano, foto, LOTE))
        pid = cur.lastrowid
        cur.execute(
            "INSERT INTO bottles (perfume_id, volume_ml, cost_price, "
            "remaining_ml, notes) VALUES (?,100,100,100,'Frasco padrao')",
            (pid,))
        cur.execute("UPDATE perfumes SET price_per_ml=? WHERE id=?", (ppm, pid))

    if dry:
        con.rollback()
    else:
        con.commit()
    con.close()

    for a in avisos:
        print(f"  aviso: {a}")
    print('=' * 50)
    print(f"{'seriam cadastrados' if dry else 'cadastrados'} : {add}")
    print(f"ja existiam : {pulou}")
    if not dry and add:
        print("\nConfira a concentracao dos dois na caixa:")
        print("    python relatorio_revisao.py")


if __name__ == '__main__':
    run(dry='--teste' in sys.argv)
