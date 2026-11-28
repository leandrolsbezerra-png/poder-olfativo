#!/usr/bin/env python3
"""
Confere a lista de etiquetas de 19/11/2026 (314 perfumes) contra o banco e
cadastra o que estiver faltando.

Rodar no PythonAnywhere:
    cd ~/poder-olfativo && python cadastrar_etiquetas_19nov.py --teste
    cd ~/poder-olfativo && python cadastrar_etiquetas_19nov.py

O que ele faz:
  1. Procura cada perfume da lista no banco (marca + nome, ignorando acento,
     pontuacao e caixa).
  2. Separa em tres grupos: ja cadastrado com o mesmo nome, ja cadastrado com
     nome diferente, e nao encontrado.
  3. Cadastra so os nao encontrados, com foto, frasco padrao de 100ml/R$100,
     preco por ml calculado e batch 'Etiquetas 19/11/2026'.

Os que ja existem nao sao tocados. Quando o nome no sistema esta diferente do
nome impresso na etiqueta, ele so avisa — alinhar e uma decisao sua:

    python cadastrar_etiquetas_19nov.py --alinhar-nomes

O --teste nao grava nada: serve pra conferir a lista antes.
"""
import os
import shutil
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, 'estoque.db')
FOTOS = os.path.join(HERE, 'static', 'perfume_photos')
FOTOS_PACOTE = os.path.join(HERE, 'static', 'perfume_photos_19nov')

sys.path.insert(0, HERE)
from add_novas_etiquetas import chave, canon, migrar, preco_por_ml, resolver_marca
from dados_etiquetas_19nov import PERFUMES, LOTE

# Tokens que indicam so a concentracao. A lista e curta de proposito:
# 'Elixir', 'Absolu' e 'Intense' costumam ser nome de produto, nao
# concentracao ('Sauvage Elixir' nao e o 'Sauvage' em outra concentracao).
CONCENTRACAO = {'edp', 'edt', 'edc', 'parfum', 'extrait', 'cologne'}

# Palavras que fazem parte da casa, nao do perfume: 'Emporio Armani Stronger
# With You' e o 'Stronger With You' da Armani. Nunca sao o que distingue um
# perfume do outro dentro da mesma marca.
LINHA_DA_CASA = {'emporio', 'parfums', 'parfum', 'perfume', 'perfumes',
                 'paris', 'london', 'prive', 'prives', 'by', 'collection'}


def palavras(nome):
    """Lista de palavras normalizadas (sem acento, sem pontuacao, minusculas)."""
    bruto = nome.replace('-', ' ').replace('/', ' ')
    return [p for p in (chave(x) for x in bruto.split()) if p]


def mesma_coisa(nome_sistema, nome_etiqueta, marcas):
    """O perfume do sistema e o mesmo da etiqueta, so escrito diferente?

    So aceita quando a diferenca entre os dois nomes for o nome da marca
    repetido no comeco ('Emporio Armani Stronger With You Intensely' x
    'Stronger With You Intensely') ou uma concentracao que esta de um lado
    so ('Hero' x 'Hero EDP').

    Nao aceita quando sobra palavra de verdade ('Aventus' x 'Aventus for
    Her') nem quando os dois lados trazem concentracoes diferentes
    ('Bleu de Chanel EDP' x 'Bleu de Chanel Parfum') — nesses casos sao
    perfumes diferentes e cada um tem a sua etiqueta.
    """
    a, b = palavras(nome_sistema), palavras(nome_etiqueta)
    if a == b:
        return True

    # um precisa estar inteiro dentro do outro, na mesma ordem
    menor, maior = (a, b) if len(a) <= len(b) else (b, a)
    if not menor:
        return False
    for i in range(len(maior) - len(menor) + 1):
        if maior[i:i + len(menor)] == menor:
            break
    else:
        return False

    sobra = maior[:i] + maior[i + len(menor):]
    sobra = [p for p in sobra if p not in marcas and p not in LINHA_DA_CASA]
    if not sobra:
        return True
    # so sobrou concentracao, e o lado curto nao declara outra
    if all(p in CONCENTRACAO for p in sobra):
        return not any(p in CONCENTRACAO for p in menor)
    return False


def achar_igual(cur, brand_id, nome, usados):
    """Perfume da marca cujo nome e exatamente este (ignorando acento e caixa)."""
    alvo = chave(nome)
    cur.execute("SELECT id, name FROM perfumes WHERE brand_id=?", (brand_id,))
    for r in cur.fetchall():
        if r['id'] not in usados and chave(r['name']) == alvo:
            return r
    return None


def achar_parecido(cur, brand_id, nome, casa, usados):
    """O mesmo perfume escrito de outro jeito, se houver um so candidato."""
    cur.execute("SELECT id, name FROM perfumes WHERE brand_id=?", (brand_id,))
    candidatos = [r for r in cur.fetchall() if r['id'] not in usados]

    marcas = set(palavras(casa))
    cur.execute("SELECT name FROM brands WHERE id=?", (brand_id,))
    linha = cur.fetchone()
    if linha:
        marcas |= set(palavras(linha['name']))

    parecidos = [r for r in candidatos if mesma_coisa(r['name'], nome, marcas)]
    # so aceita quando a resposta e unica: com dois candidatos nao da pra
    # saber qual e, e um palpite aqui vira etiqueta errada
    return parecidos[0] if len(parecidos) == 1 else None


def nome_foto_livre(nome, casa):
    """Nome de arquivo no padrao do sistema, sem sobrescrever foto existente."""
    base = f"{nome} {casa}".replace('/', '-')
    cand = base + '.jpg'
    if not os.path.exists(os.path.join(FOTOS, cand)):
        return cand, False
    return cand, True      # ja existe: reaproveita a foto que ja esta la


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
    iguais, divergentes, novos, sem_foto = [], [], [], []
    usados = set()       # um perfume do sistema nao pode casar com duas etiquetas

    # Resolve a marca de cada item uma vez so
    itens = []
    for cod, casa, nome, conc, estilo, _revisar in PERFUMES:
        brand_id = resolver_marca(cur, casa, marcas_novas, avisos, dry)
        itens.append((cod, casa, nome, conc, estilo, brand_id))

    # PASSADA 1 — so os nomes que batem exatamente.
    #
    # Precisa vir antes de qualquer aproximacao: o sistema tem o
    # 'Club de Nuit Intense Man Extrait', e a etiqueta PO-008 e o
    # 'Club de Nuit Intense Man' comum. Numa passada so, o PO-008 pegaria
    # o Extrait por semelhanca e o renomearia — o Extrait perderia os
    # frascos e o historico dele pra um perfume que nem e ele.
    pendentes = []
    for cod, casa, nome, conc, estilo, brand_id in itens:
        achado = None
        if brand_id != -1:
            achado = achar_igual(cur, brand_id, nome, usados)
        if achado is not None:
            iguais.append((cod, casa, nome))
            usados.add(achado['id'])
        else:
            pendentes.append((cod, casa, nome, conc, estilo, brand_id))

    # PASSADA 2 — o que sobrou: tenta o mesmo perfume escrito de outro jeito
    for cod, casa, nome, conc, estilo, brand_id in pendentes:
        achado = None
        if brand_id != -1:
            achado = achar_parecido(cur, brand_id, nome, casa, usados)

        if achado is not None:
            divergentes.append((cod, casa, achado['id'], achado['name'], nome))
            usados.add(achado['id'])
            if alinhar and not dry:
                cur.execute("UPDATE perfumes SET name=? WHERE id=?", (nome, achado['id']))
            continue

        # nao encontrado: cadastra
        foto_pacote = os.path.join(FOTOS_PACOTE, cod + '.jpeg')
        if not os.path.exists(foto_pacote):
            foto_pacote = os.path.join(FOTOS_PACOTE, cod + '.jpg')
        destino, reaproveita = nome_foto_livre(nome, casa)

        if reaproveita:
            foto = destino
        elif os.path.exists(foto_pacote):
            foto = destino
            if not dry:
                shutil.copyfile(foto_pacote, os.path.join(FOTOS, destino))
        else:
            foto = None
            sem_foto.append(f"{casa} - {nome}")

        novos.append((cod, casa, nome, conc, estilo, foto))
        if dry:
            continue

        cur.execute(
            "INSERT INTO perfumes (brand_id, name, concentration, gender, style, "
            "photo_filename, batch) VALUES (?,?,?,?,?,?,?)",
            (brand_id, nome, conc, '', estilo, foto, LOTE))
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

    print('=' * 60)
    print(f"na lista da grafica      : {len(PERFUMES)}")
    print(f"ja cadastrados, iguais   : {len(iguais)}")
    print(f"ja cadastrados, nome dif.: {len(divergentes)}")
    print(f"{'seriam cadastrados' if dry else 'cadastrados'}       : {len(novos)}")
    if sem_foto:
        print(f"cadastrados sem foto     : {len(sem_foto)}")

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
        for cod, casa, nome, conc, estilo, foto in novos:
            marca_foto = '' if foto else '   [SEM FOTO]'
            print(f"  {cod}  {casa} - {nome} ({conc}, {estilo}){marca_foto}")

    if divergentes:
        print(f"\nNOME DIFERENTE DO DA ETIQUETA ({len(divergentes)}):")
        print("  no sistema  ->  na etiqueta")
        for cod, casa, pid, atual, novo in divergentes:
            print(f"  {cod}  {casa}: {atual!r}  ->  {novo!r}")
        if alinhar:
            print("\n  (--alinhar-nomes: os nomes acima foram atualizados"
                  f"{' — em modo teste, nada gravado' if dry else ''})")
        else:
            print("\n  Para deixar o sistema igual a etiqueta, rode:")
            print("      python cadastrar_etiquetas_19nov.py --alinhar-nomes")

    if sem_foto:
        print(f"\nSEM FOTO ({len(sem_foto)}):")
        for f in sem_foto:
            print(f"  - {f}")

    if dry:
        print("\nNada gravado. Rode sem --teste para aplicar.")
    else:
        print(f"\nOs novos entraram no lote '{LOTE}'.")
        print("Agora rode:  python gerar_fotos_arco.py")
        print("e depois Reload na aba Web.")


if __name__ == '__main__':
    run(dry='--teste' in sys.argv, alinhar='--alinhar-nomes' in sys.argv)
