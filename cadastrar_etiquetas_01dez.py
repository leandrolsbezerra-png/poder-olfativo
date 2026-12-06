#!/usr/bin/env python3
"""
Confere o lote de etiquetas de 01/12/2026 contra o banco e cadastra o que
estiver faltando.

Rodar no PythonAnywhere:
    cd ~/poder-olfativo && python cadastrar_etiquetas_01dez.py --teste
    cd ~/poder-olfativo && python cadastrar_etiquetas_01dez.py

Usa o mesmo motor de comparacao do lote de 19/11: duas passadas (primeiro os
nomes que batem exatamente, so depois as variacoes de escrita), marcas irmas
('Rasasi' e 'Rasasi Exclusive' sao a mesma casa) e desempate por
concentracao. Quando sobra duvida, NAO cadastra e NAO renomeia — avisa, pra
nao criar duplicata nem roubar os frascos de um perfume que ja existe.

As fotos ja vem no repositorio, em static/perfume_photos/, baixadas no Mac
por baixar_fotos_01dez.py (o PythonAnywhere gratuito nao alcanca o fimgs.net).

    --teste         : so mostra o que faria, nao grava nada
    --alinhar-nomes : alem de cadastrar, acerta o nome dos que ja existem
                      escritos de outro jeito
"""
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, 'estoque.db')
FOTOS = os.path.join(HERE, 'static', 'perfume_photos')

sys.path.insert(0, HERE)
from add_novas_etiquetas import chave, migrar, preco_por_ml, resolver_marca
from cadastrar_etiquetas_19nov import (CONCENTRACAO, achar_igual,
                                       achar_parecido, irmas, palavras)
from dados_etiquetas_01dez import LOTE, PERFUMES, nome_foto

EXTENSOES = ('.jpg', '.jpeg', '.png', '.webp', '.avif')


def achar_parecido_estrito(cur, ids, nome, casa, conc, usados):
    """achar_parecido, sem deixar 'Parfum' e 'Extrait' no fim do nome
    passarem por simples notacao de concentracao.

    O motor de 19/11 trata '212 Men' e '212 Men Parfum' como o mesmo
    perfume escrito de dois jeitos. A regra existe pra casar 'Hero' com
    'Hero EDP', e ali esta certa. Mas a Carolina Herrera tem os dois de
    verdade: o 212 Men antigo e o 212 Men Parfum, que e outro produto.
    Casar os dois renomearia o antigo, levando junto frascos e historico,
    e o novo nunca seria cadastrado. Mesma coisa com o 'Blue Talisman' e o
    'Blue Talisman Extrait' da Ex Nihilo.

    Entao, quando a unica diferenca entre os nomes e uma concentracao, a
    coluna concentracao tem que bater tambem. Se ela estiver vazia no
    sistema nao da pra decidir, e o item vai pra conferencia a mao em vez
    de ser casado ou duplicado no chute.
    """
    achado, empatados = achar_parecido(cur, ids, nome, casa, usados)
    if achado is None:
        return achado, empatados

    dif = set(palavras(achado['name'])) ^ set(palavras(nome))
    if not dif or not all(p in CONCENTRACAO for p in dif):
        return achado, empatados          # a diferenca nao e so concentracao

    no_sistema = chave(achado['concentration'] or '')
    if not no_sistema:
        return None, [achado]             # sem dado pra decidir: conferir
    if no_sistema != chave(conc or ''):
        return None, []                   # produtos diferentes: cadastra
    return achado, empatados


def foto_no_disco(marca, nome, conc):
    """O arquivo da foto que esta em static/perfume_photos/, em qualquer
    extensao. Varios perfumes antigos estao em .png ou .avif."""
    base = os.path.splitext(nome_foto(marca, nome, conc))[0]
    for ext in EXTENSOES:
        if os.path.exists(os.path.join(FOTOS, base + ext)):
            return base + ext
    return None


def run(dry=False, alinhar=False):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    if dry:
        print(">>> MODO TESTE: nada vai ser gravado no banco.\n")

    migrar(cur)
    ppm = preco_por_ml(cur)
    print(f"preco por ml do frasco padrao: R$ {ppm:.4f}\n")

    marcas_novas, avisos = [], []
    iguais, divergentes, novos, sem_foto, ambiguos = [], [], [], [], []
    usados = set()      # um perfume do sistema nao pode casar com duas etiquetas

    itens = []
    for frag_id, casa, nome, conc, genero, estilo, _revisar in PERFUMES:
        brand_id = resolver_marca(cur, casa, marcas_novas, avisos, dry)
        itens.append((casa, nome, conc, genero, estilo, brand_id,
                      irmas(cur, brand_id, casa)))

    # PASSADA 1 — so os nomes identicos. Precisa vir antes de qualquer
    # aproximacao: 'Gris Charnel' e 'Gris Charnel Extrait' sao dois perfumes,
    # e numa passada so o primeiro poderia agarrar o segundo e renomea-lo.
    pendentes = []
    for casa, nome, conc, genero, estilo, brand_id, ids in itens:
        achado = achar_igual(cur, ids, nome, usados)
        if achado is not None:
            iguais.append(f"{casa} - {nome}")
            usados.add(achado['id'])
        else:
            pendentes.append((casa, nome, conc, genero, estilo, brand_id, ids))

    # PASSADA 2 — o que sobrou: o mesmo perfume escrito de outro jeito
    for casa, nome, conc, genero, estilo, brand_id, ids in pendentes:
        achado, empatados = achar_parecido_estrito(cur, ids, nome, casa, conc, usados)

        if empatados:
            ambiguos.append((casa, nome, empatados))
            continue

        if achado is not None:
            onde = '' if achado['marca'] == casa else f" [marca '{achado['marca']}']"
            divergentes.append((casa + onde, achado['id'], achado['name'], nome))
            usados.add(achado['id'])
            if alinhar and not dry:
                cur.execute("UPDATE perfumes SET name=? WHERE id=?", (nome, achado['id']))
            continue

        foto = foto_no_disco(casa, nome, conc)
        if foto is None:
            sem_foto.append(f"{casa} - {nome}")

        novos.append((casa, nome, conc, estilo, foto))
        if dry:
            continue

        cur.execute(
            "INSERT INTO perfumes (brand_id, name, concentration, gender, style, "
            "photo_filename, batch) VALUES (?,?,?,?,?,?,?)",
            (brand_id, nome, conc, genero, estilo, foto, LOTE))
        pid = cur.lastrowid
        # O que acabou de ser criado nao pode ser candidato pro resto da
        # lista. A Matiere Premiere tem dois 'Vanilla Powder', um EDP e um
        # Extrait: sem isto, o Extrait encontrava o EDP cadastrado dois
        # itens antes, casava com ele e nunca entrava. No modo teste o
        # problema nao aparecia, porque la nada e gravado.
        usados.add(pid)
        cur.execute(
            "INSERT INTO bottles (perfume_id, volume_ml, cost_price, remaining_ml, notes) "
            "VALUES (?,100,100,100,'Frasco padrao')", (pid,))
        cur.execute("UPDATE perfumes SET price_per_ml=? WHERE id=?", (ppm, pid))

    if dry:
        con.rollback()
    else:
        con.commit()
    con.close()

    print('=' * 60)
    print(f"na lista de 01/12        : {len(PERFUMES)}")
    print(f"ja cadastrados, iguais   : {len(iguais)}")
    print(f"ja cadastrados, nome dif.: {len(divergentes)}")
    print(f"{'seriam cadastrados' if dry else 'cadastrados'}       : {len(novos)}")
    if ambiguos:
        print(f"ambiguos, nao mexidos    : {len(ambiguos)}")
    if sem_foto:
        print(f"{'ficariam' if dry else 'ficaram'} sem foto       : {len(sem_foto)}")

    if marcas_novas:
        unicas = sorted(set(marcas_novas))
        print(f"\nmarcas {'que seriam criadas' if dry else 'criadas'} ({len(unicas)}):")
        print('  ' + ', '.join(unicas))
    if avisos:
        print(f"\nconferir nas marcas ({len(set(avisos))}):")
        for a in dict.fromkeys(avisos):
            print(f"  - {a}")

    if novos:
        print(f"\n{'SERIAM CADASTRADOS' if dry else 'CADASTRADOS'} ({len(novos)}):")
        for casa, nome, conc, estilo, foto in novos:
            marca_foto = '' if foto else '   [SEM FOTO]'
            print(f"  {casa} - {nome} ({conc}, {estilo}){marca_foto}")

    if divergentes:
        print(f"\nJA EXISTEM COM OUTRO NOME ({len(divergentes)}):")
        print("  no sistema  ->  nesta lista")
        for casa, pid, atual, novo in divergentes:
            print(f"  {casa}: {atual!r}  ->  {novo!r}")
        if alinhar:
            print("\n  (--alinhar-nomes: os nomes acima foram atualizados"
                  f"{' — em modo teste, nada gravado' if dry else ''})")
        else:
            print("\n  Para deixar o sistema igual a esta lista, rode:")
            print("      python cadastrar_etiquetas_01dez.py --alinhar-nomes")

    if ambiguos:
        print(f"\nAMBIGUOS - CONFERIR A MAO ({len(ambiguos)}):")
        print("  Mais de um perfume do sistema corresponde ao da lista e nao da")
        print("  pra saber qual e. Nao foi cadastrado nem renomeado, pra nao duplicar.")
        for casa, nome, empatados in ambiguos:
            print(f"  {casa} - {nome!r} pode ser:")
            for r in empatados:
                print(f"        id {r['id']}: {r['name']!r} ({r['concentration']})")
        print("\n  Pra apontar um deles, use:")
        print("      python renomear_perfume.py <id> \"<nome>\"")

    if sem_foto:
        print(f"\nSEM FOTO ({len(sem_foto)}):")
        print("  Esses tres nao tem pagina no Fragrantica. Suba a foto pela")
        print("  propria pagina do perfume no sistema.")
        for f in sem_foto:
            print(f"  - {f}")

    if dry:
        print("\nNada gravado. Rode sem --teste para aplicar.")
    else:
        print(f"\nOs novos entraram no lote '{LOTE}'.")
        print("Na pagina Etiquetas: filtro por lote 'Etiquetas 01/12/2026'.")


if __name__ == '__main__':
    run(dry='--teste' in sys.argv, alinhar='--alinhar-nomes' in sys.argv)
