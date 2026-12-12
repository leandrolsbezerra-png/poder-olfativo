#!/usr/bin/env python3
"""
Motor de cadastro dos lotes avulsos (os add_lote_<dia>.py).

Cada add_lote_<dia>.py e so a lista do dia mais uma chamada daqui. Isso
existe porque a lista muda todo dia e o motor nao: antes cada lote era uma
copia do script anterior, e um conserto feito num nao chegava nos outros.

Nao confundir com o cadastrar_etiquetas_<data>.py, que e o motor dos lotes
grandes (112 itens), com casamento de nome por aproximacao e marcas irmas.
Aqui a lista e curta e vem conferida a mao, entao a regra e mais apertada:
na duvida nao cadastra.

Campos de cada item:
    (marca, nome, concentracao, genero, estilo, ano, arquivo da foto)
"""
import os
import sqlite3
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(AQUI, 'estoque.db')
FOTOS = os.path.join(AQUI, 'static', 'perfume_photos')

sys.path.insert(0, AQUI)
from add_novas_etiquetas import chave, preco_por_ml, resolver_marca
from cadastrar_etiquetas_19nov import CONCENTRACAO, palavras


def ja_cadastrado(cur, brand_id, nome, conc):
    """Esse perfume ja existe nessa marca? Devolve (linha, motivo).

    Alem do nome igual, pega o nome escrito de outro jeito — acento,
    pontuacao, espaco a mais. E, quando a unica diferenca entre os dois
    nomes e uma concentracao ('Mahd Al Dhahab' x 'Mahd Al Dhahab Extrait'),
    so considera o mesmo perfume se a coluna concentracao bater tambem:
    tem marca com os dois de verdade, e sao produtos diferentes. Se a
    concentracao do sistema estiver vazia, nao da pra decidir — devolve
    'conferir' em vez de cadastrar por cima ou duplicar no chute.
    """
    alvo = chave(nome)
    for r in cur.execute("SELECT id, name, concentration FROM perfumes "
                         "WHERE brand_id=?", (brand_id,)).fetchall():
        if chave(r['name']) == alvo:
            return r, 'igual'

        dif = set(palavras(r['name'])) ^ set(palavras(nome))
        if dif and all(p in CONCENTRACAO for p in dif):
            no_sistema = chave(r['concentration'] or '')
            if not no_sistema:
                return r, 'conferir'
            if no_sistema == chave(conc or ''):
                return r, 'igual'
            # concentracoes diferentes: sao dois produtos, segue o baile
    return None, None


def cadastrar(perfumes, lote, dry=False, db=None):
    con = sqlite3.connect(db or DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    if dry:
        print(">>> MODO TESTE: nada vai ser gravado no banco.\n")

    ppm = preco_por_ml(cur)
    avisos, criadas = [], []
    add = pulou = conferir = 0

    for marca, nome, conc, genero, estilo, ano, foto in perfumes:
        brand_id = resolver_marca(cur, marca, criadas, avisos, dry)
        # no modo teste resolver_marca devolve -1 em vez de criar a marca
        if brand_id < 0:
            print(f"+ {marca} — {nome} ({conc})  [marca nova]")
            add += 1
            continue

        achado, motivo = ja_cadastrado(cur, brand_id, nome, conc)
        if motivo == 'igual':
            print(f"= {marca} — {nome}: ja existe como "
                  f"'{achado['name']}' (id={achado['id']})")
            pulou += 1
            continue
        if motivo == 'conferir':
            print(f"? {marca} — {nome}: parece o '{achado['name']}' "
                  f"(id={achado['id']}), que esta sem concentracao no sistema. "
                  f"NAO cadastrei — confira a mao.")
            conferir += 1
            continue

        if foto and not os.path.exists(os.path.join(FOTOS, foto)):
            print(f"! {marca} — {nome}: foto '{foto}' nao esta no repositorio")
            foto = None

        print(f"+ {marca} — {nome} ({conc}, {genero}, {ano})")
        add += 1
        if dry:
            continue

        cur.execute(
            "INSERT INTO perfumes (brand_id, name, concentration, gender, "
            "style, year, photo_filename, batch) VALUES (?,?,?,?,?,?,?,?)",
            (brand_id, nome, conc, genero, estilo, ano, foto, lote))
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
    if conferir:
        print(f"pra conferir a mao : {conferir}")
    return add, pulou, conferir
