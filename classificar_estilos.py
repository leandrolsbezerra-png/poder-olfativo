#!/usr/bin/env python3
"""
Arruma a coluna 'style' de todos os perfumes: Árabe, Design ou Nicho.

Hoje o sistema so tem dois estilos e eles entraram misturados — tem casa
arabe marcada como Design, tem nicho marcado como Árabe. Quem decide o
estilo e a CASA, nao o perfume: toda Lattafa e arabe, todo Xerjoff e nicho,
toda Dior e design. Entao a regra mora numa tabela de marcas e o script so
aplica.

Rodar no PythonAnywhere:
    cd ~/poder-olfativo && python classificar_estilos.py --teste
    cd ~/poder-olfativo && python classificar_estilos.py

O --teste mostra marca por marca o que mudaria e nao grava nada. Marca que
nao esta na tabela NAO e tocada — aparece na lista do fim, pra ser
classificada aqui no arquivo antes de rodar de novo.

Onde a linha e discutivel, esta comentado. Trocar de ideia e so mudar o
estilo na tabela e rodar outra vez: o script nao depende do que ja esta
gravado, ele reescreve a partir da marca.
"""
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, 'estoque.db')

sys.path.insert(0, HERE)
from add_novas_etiquetas import canon

ARABE = 'Árabe'
DESIGN = 'Design'
NICHO = 'Nicho'

# ───────────────────────── casas arabes ─────────────────────────
# Casas do Golfo. O que define e a origem da casa, nao o cheiro: um
# Lattafa floral continua arabe.
MARCAS_ARABE = [
    'Afnan', 'Al Haramain', 'Al Wataniah', 'Arabiyat Prestige', 'Armaf',
    'Asdaaf', 'Asdaaf · Lattafa', 'Aurora Scents', 'Bidaya', 'Coleção Árabe',
    'French Avenue', 'Imperial Parfums', 'Khadlaj', 'Lattafa',
    'Maison Alhambra', 'Maison Asrar', 'Mykonos', 'Nusuk', 'Orientica',
    'Rasasi', 'Rasasi Exclusive', 'Rayhaan', 'Riiffs', 'Zimaya',
]

# ───────────────────────── nicho ─────────────────────────
# Casa independente, distribuicao fechada, preco de nicho.
MARCAS_NICHO = [
    'Amouage',        # casa de Oma, mas o mercado vende como nicho, nao como arabe
    'Argos',
    'BDK Parfums', 'Byredo', 'Casamorati 1888', 'Creed', 'Ex Nihilo',
    'Goldfield & Banks', 'Gritti', 'Initio Parfums Privés',
    'Jo Malone London',   # grupo grande, mas o cliente compra como nicho
    'Kajal',          # casa de Dubai posicionada como nicho, nao como arabe
    'Le Labo', 'Maison Crivelli', 'Maison Francis Kurkdjian', 'Mancera',
    'Matière Première', 'Memo Paris', 'Mes Bisous', 'Montale', 'Nishane',
    'Parfums de Marly', 'Roja Parfums', 'Sospiro Perfumes',
    'Stéphane Humbert Lucas 777', 'Tiziana Terenzi', 'Xerjoff',
]

# ───────────────────────── design ─────────────────────────
# Grife e marca de perfumaria grande, vendida em loja de departamento.
MARCAS_DESIGN = [
    'Armani', 'Giorgio Armani', 'Azzaro', 'Burberry', 'Bvlgari',
    'Calvin Klein', 'Carolina Herrera', 'Chanel', 'Chloé', 'Coach', 'Dior',
    'Dolce & Gabbana', 'Givenchy', 'Gucci', 'Hermès', 'Hugo Boss',
    'Issey Miyake', 'Jean Paul Gaultier', 'Jimmy Choo', 'Kenzo', 'Lacoste',
    'Lancôme', 'Loewe',
    'Louis Vuitton',      # casa de moda, distribuicao propria — fica em design
    'Maison Margiela',    # a linha Replica e de grife, vendida em todo lugar
    'Mercedes-Benz', 'Michael Kors', 'Montblanc', 'Moschino', 'Mugler',
    'Narciso Rodriguez', 'Paco Rabanne', 'Rabanne', 'Prada', 'Ralph Lauren',
    'Tom Ford',           # grife; a Private Blend e cara, mas a casa e de grife
    'Valentino', 'Versace', 'Viktor & Rolf', 'Yves Saint Laurent', 'Zara',
]

TABELA = {}
for _lista, _estilo in ((MARCAS_ARABE, ARABE), (MARCAS_NICHO, NICHO),
                        (MARCAS_DESIGN, DESIGN)):
    for _m in _lista:
        TABELA[canon(_m)] = _estilo


def run(dry=False):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    if dry:
        print(">>> MODO TESTE: nada vai ser gravado no banco.\n")

    cur.execute("SELECT p.id, p.name, p.style, b.name AS marca "
                "FROM perfumes p LEFT JOIN brands b ON b.id=p.brand_id "
                "ORDER BY b.name, p.name")
    linhas = cur.fetchall()

    mudancas = {}      # marca -> [(id, nome, de, para)]
    ja_certo = {}      # marca -> quantos
    sem_regra = {}     # marca -> [nomes]
    quadro = {}        # estilo -> quantos, como fica DEPOIS de aplicar

    for r in linhas:
        marca = r['marca'] or '(sem marca)'
        atual = (r['style'] or '').strip()
        alvo = TABELA.get(canon(marca))

        # o quadro e contado a partir do destino, nao do banco: em modo teste
        # o rollback ja desfez tudo e uma consulta aqui devolveria o estado
        # velho com o rotulo de novo
        final = alvo if alvo is not None else (atual or '(vazio)')
        quadro[final] = quadro.get(final, 0) + 1

        if alvo is None:
            sem_regra.setdefault(marca, []).append(r['name'])
            continue
        if atual == alvo:
            ja_certo[marca] = ja_certo.get(marca, 0) + 1
            continue
        mudancas.setdefault(marca, []).append((r['id'], r['name'], atual or '(vazio)', alvo))
        if not dry:
            cur.execute("UPDATE perfumes SET style=? WHERE id=?", (alvo, r['id']))

    if dry:
        con.rollback()
    else:
        con.commit()
    con.close()

    total_mud = sum(len(v) for v in mudancas.values())
    print('=' * 62)
    print(f"perfumes no banco        : {len(linhas)}")
    print(f"ja estavam certos        : {sum(ja_certo.values())}")
    print(f"{'mudariam de estilo' if dry else 'mudaram de estilo'}       : {total_mud}")
    print(f"marca fora da tabela     : {sum(len(v) for v in sem_regra.values())}")

    if mudancas:
        print(f"\n{'MUDARIAM' if dry else 'MUDARAM'} ({total_mud}):")
        for marca in sorted(mudancas):
            itens = mudancas[marca]
            de_para = sorted({f"{de} -> {para}" for _i, _n, de, para in itens})
            print(f"\n  {marca}  ({len(itens)} perfume(s))   {', '.join(de_para)}")
            for pid, nome, de, para in itens[:6]:
                print(f"      id {pid:>4}  {nome}   [{de} -> {para}]")
            if len(itens) > 6:
                print(f"      ... e mais {len(itens) - 6}")

    if sem_regra:
        print(f"\nMARCAS FORA DA TABELA ({len(sem_regra)}) — nao foram tocadas:")
        print("  Classifique cada uma em classificar_estilos.py e rode de novo.")
        for marca in sorted(sem_regra):
            nomes = sem_regra[marca]
            exemplo = ', '.join(nomes[:3]) + ('...' if len(nomes) > 3 else '')
            print(f"  - {marca}  ({len(nomes)}): {exemplo}")

    print(f"\nComo {'ficaria' if dry else 'ficou'} o quadro:")
    for estilo in (ARABE, DESIGN, NICHO):
        print(f"  {estilo:<8}: {quadro.get(estilo, 0)}")
    outros = {k: v for k, v in quadro.items() if k not in (ARABE, DESIGN, NICHO)}
    for k, v in sorted(outros.items()):
        print(f"  {k:<8}: {v}   (fora dos tres)")

    if dry:
        print("\nNada gravado. Rode sem --teste para aplicar.")
    else:
        print("\nPronto. Agora Reload na aba Web.")


if __name__ == '__main__':
    run(dry='--teste' in sys.argv)
