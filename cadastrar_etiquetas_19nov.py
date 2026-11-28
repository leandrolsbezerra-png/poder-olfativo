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


def irmas(cur, brand_id, casa):
    """Todas as linhas de marca que sao a mesma casa.

    O sistema tem a mesma casa escrita de dois jeitos em linhas separadas
    ('Armani' e 'Giorgio Armani', 'Rabanne' e 'Paco Rabanne') e os perfumes
    ficaram divididos entre elas. Procurar so dentro de uma faria o script
    cadastrar de novo um perfume que ja existe na outra.
    """
    alvo = canon(casa)
    cur.execute("SELECT id, name FROM brands")
    ids = [r['id'] for r in cur.fetchall() if canon(r['name']) == alvo]
    if brand_id != -1 and brand_id not in ids:
        ids.append(brand_id)
    return ids


def candidatos_da_casa(cur, ids, usados):
    if not ids:
        return []
    marcas = ','.join('?' * len(ids))
    cur.execute(f"SELECT p.id, p.name, p.concentration, b.name AS marca "
                f"FROM perfumes p JOIN brands b ON b.id=p.brand_id "
                f"WHERE p.brand_id IN ({marcas})", ids)
    return [r for r in cur.fetchall() if r['id'] not in usados]


def achar_igual(cur, ids, nome, usados):
    """Perfume da casa cujo nome e exatamente este (ignorando acento e caixa)."""
    alvo = chave(nome)
    for r in candidatos_da_casa(cur, ids, usados):
        if chave(r['name']) == alvo:
            return r
    return None


def conc_no_nome(nome):
    """A concentracao escrita no fim do nome, se houver."""
    ps = palavras(nome)
    return ps[-1] if ps and ps[-1] in CONCENTRACAO else None


def achar_parecido(cur, ids, nome, casa, usados):
    """O mesmo perfume escrito de outro jeito.

    Devolve (achado, ambiguos). Com mais de um candidato e sem como
    desempatar, devolve (None, candidatos): ai nao da pra escolher e
    tambem NAO da pra cadastrar como novo, senao vira duplicata.
    """
    candidatos = candidatos_da_casa(cur, ids, usados)

    marcas = set(palavras(casa))
    for r in candidatos:
        marcas |= set(palavras(r['marca']))

    parecidos = [r for r in candidatos if mesma_coisa(r['name'], nome, marcas)]
    if len(parecidos) == 1:
        return parecidos[0], []
    if not parecidos:
        return None, []

    # Varios candidatos com o mesmo nome e concentracoes diferentes: o sistema
    # tem dois 'Luna Rossa Carbon', um EDT e um EDP, e a etiqueta diz
    # 'Luna Rossa Carbon EDP'. A coluna concentracao desempata.
    alvo = conc_no_nome(nome)
    if alvo:
        pela_conc = [r for r in parecidos if chave(r['concentration'] or '') == alvo]
        if len(pela_conc) == 1:
            return pela_conc[0], []

    # Empate que a concentracao nao resolve: a etiqueta 'Prada L'Homme' nao diz
    # concentracao e o sistema tem dois "L'Homme", um EDP e um EDT. Cadastrar
    # criaria um terceiro. Fica pra conferencia.
    return None, parecidos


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
    iguais, divergentes, novos, sem_foto, ambiguos = [], [], [], [], []
    usados = set()       # um perfume do sistema nao pode casar com duas etiquetas

    # Resolve a marca de cada item uma vez so
    itens = []
    for cod, casa, nome, conc, estilo, _revisar in PERFUMES:
        brand_id = resolver_marca(cur, casa, marcas_novas, avisos, dry)
        itens.append((cod, casa, nome, conc, estilo, brand_id,
                      irmas(cur, brand_id, casa)))

    # PASSADA 1 — so os nomes que batem exatamente.
    #
    # Precisa vir antes de qualquer aproximacao: o sistema tem o
    # 'Club de Nuit Intense Man Extrait', e a etiqueta PO-008 e o
    # 'Club de Nuit Intense Man' comum. Numa passada so, o PO-008 pegaria
    # o Extrait por semelhanca e o renomearia — o Extrait perderia os
    # frascos e o historico dele pra um perfume que nem e ele.
    pendentes = []
    for cod, casa, nome, conc, estilo, brand_id, ids in itens:
        achado = achar_igual(cur, ids, nome, usados)
        if achado is not None:
            iguais.append((cod, casa, nome))
            usados.add(achado['id'])
        else:
            pendentes.append((cod, casa, nome, conc, estilo, brand_id, ids))

    # PASSADA 2 — o que sobrou: tenta o mesmo perfume escrito de outro jeito
    for cod, casa, nome, conc, estilo, brand_id, ids in pendentes:
        achado, empatados = achar_parecido(cur, ids, nome, casa, usados)

        if empatados:
            ambiguos.append((cod, casa, nome, empatados))
            continue

        if achado is not None:
            onde = '' if achado['marca'] == casa else f" [marca '{achado['marca']}']"
            divergentes.append((cod, casa + onde, achado['id'], achado['name'], nome))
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
    if ambiguos:
        print(f"ambiguos, nao mexidos    : {len(ambiguos)}")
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

    if ambiguos:
        print(f"\nAMBIGUOS - CONFERIR A MAO ({len(ambiguos)}):")
        print("  Mais de um perfume do sistema corresponde a etiqueta e nao da pra")
        print("  saber qual e. Nao foi cadastrado nem renomeado, pra nao duplicar.")
        for cod, casa, nome, empatados in ambiguos:
            print(f"  {cod}  {casa} - etiqueta {nome!r} pode ser:")
            for r in empatados:
                print(f"        id {r['id']}: {r['name']!r} ({r['concentration']})")
        print("\n  Pra apontar um deles, use:")
        print("      python renomear_perfume.py <id> \"<nome da etiqueta>\"")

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
