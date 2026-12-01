#!/usr/bin/env python3
"""
Baixa, do CDN do Fragrantica, a foto de cada perfume do lote de 01/12/2026 e
grava em static/perfume_photos/ com o nome que o sistema espera.

Roda no Mac, nao no PythonAnywhere: a conta gratuita do PythonAnywhere so
deixa sair para uma lista de dominios, e o fimgs.net nao esta nela. As fotos
vao pro servidor pelo git, junto com o resto.

Uso:
    python baixar_fotos_01dez.py            # baixa o que falta
    python baixar_fotos_01dez.py --tudo     # rebaixa todas

Nunca sobrescreve foto que ja esta la — inclusive quando a que existe esta em
outra extensao (.png, .avif), que e o caso de varios perfumes antigos.
Depois de rodar:  python gerar_fotos_arco.py
"""
import os
import sys
import time
import urllib.error
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
FOTOS = os.path.join(AQUI, 'static', 'perfume_photos')

sys.path.insert(0, AQUI)
from dados_etiquetas_01dez import PERFUMES, nome_foto

CDN = 'https://fimgs.net/mdimg/perfume/375x500.{}.jpg'
AGENTE = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
          '(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')
EXTENSOES = ('.jpg', '.jpeg', '.png', '.webp', '.avif')


def ja_existe(destino):
    """A foto ja esta la, em qualquer extensao? Devolve o nome do arquivo."""
    base = os.path.splitext(destino)[0]
    for ext in EXTENSOES:
        if os.path.exists(os.path.join(FOTOS, base + ext)):
            return base + ext
    return None


def baixar(frag_id, caminho):
    req = urllib.request.Request(CDN.format(frag_id), headers={
        'User-Agent': AGENTE,
        'Referer': 'https://www.fragrantica.com.br/',
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        dados = r.read()
    # pagina de erro devolvida como 200 nao comeca com o cabecalho JPEG
    if len(dados) < 2000 or dados[:2] != b'\xff\xd8':
        raise ValueError(f'resposta nao e JPEG ({len(dados)} bytes)')
    with open(caminho, 'wb') as f:
        f.write(dados)
    return len(dados)


def main():
    refazer = '--tudo' in sys.argv
    os.makedirs(FOTOS, exist_ok=True)

    baixadas = pulados = sem_id = 0
    erros, sem_link = [], []

    for frag_id, marca, nome, conc, _genero, _estilo, _revisar in PERFUMES:
        rotulo = f'{marca} - {nome}'

        if not frag_id:
            sem_id += 1
            sem_link.append(rotulo)
            continue

        destino = nome_foto(marca, nome, conc)
        existente = ja_existe(destino)
        if existente and not refazer:
            pulados += 1
            continue

        try:
            n = baixar(frag_id, os.path.join(FOTOS, destino))
            baixadas += 1
            print(f'  ok  {destino}  ({n // 1024} KB)')
        except (urllib.error.URLError, ValueError, OSError) as e:
            erros.append(f'{rotulo}  [id {frag_id}]: {e}')
            print(f'  !!  {rotulo}: {e}')
        time.sleep(0.4)      # educado com o CDN

    print('\n' + '=' * 56)
    print(f'na lista      : {len(PERFUMES)}')
    print(f'baixadas      : {baixadas}')
    print(f'ja existiam   : {pulados}')
    print(f'sem link      : {sem_id}')
    if erros:
        print(f'com erro      : {len(erros)}')
        for e in erros:
            print(f'  - {e}')
    if sem_link:
        print(f'\nsem pagina no Fragrantica ({len(sem_link)}) — foto a mao:')
        for s in sem_link:
            print(f'  - {s}')
    if baixadas:
        print('\nAgora rode:  python gerar_fotos_arco.py')


if __name__ == '__main__':
    main()
