#!/usr/bin/env python3
"""
Gera, para cada foto de frasco, uma versão com o fundo branco já fundido no
creme (#f4efe6) do arco da etiqueta 45,7×25mm.

Por que isso existe: na tela o CSS resolve sozinho, com
`mix-blend-mode: multiply` — o branco da foto vira o creme do arco. Mas o
html2canvas, que é quem monta o "Salvar PDF" e o "Salvar PNG", ignora
blend mode. Sem isso, o PDF que vai pra gráfica sai com um retângulo branco
dentro do arco em vez do creme.

A conta é a mesma do multiply (canal a canal, cor × creme ÷ 255), aplicada na
imagem inteira. Não há recorte nem detecção de fundo, então não existe risco
de comer detalhe claro do frasco: o resultado é exatamente o que já aparece
na tela hoje.

Uso:
    python gerar_fotos_arco.py            # gera o que falta
    python gerar_fotos_arco.py --tudo     # refaz todas
"""
import os
import sys

from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
ORIGEM = os.path.join(AQUI, 'static', 'perfume_photos')
DESTINO = os.path.join(AQUI, 'static', 'perfume_photos_arco')
CREME = (244, 239, 230)
EXTENSOES = ('.jpg', '.jpeg', '.png', '.webp', '.avif')


def fundir(caminho_entrada, caminho_saida):
    img = Image.open(caminho_entrada)
    # PNG com transparência: o que é transparente já é creme
    if img.mode in ('RGBA', 'LA', 'P'):
        img = img.convert('RGBA')
        fundo = Image.new('RGB', img.size, CREME)
        fundo.paste(img, mask=img.split()[-1])
        img = fundo
    else:
        img = img.convert('RGB')

    creme = Image.new('RGB', img.size, CREME)
    from PIL import ImageChops
    img = ImageChops.multiply(img, creme)
    img.save(caminho_saida, 'JPEG', quality=92, optimize=True, subsampling=0)


def main():
    refazer = '--tudo' in sys.argv
    os.makedirs(DESTINO, exist_ok=True)

    arquivos = sorted(
        f for f in os.listdir(ORIGEM)
        if f.lower().endswith(EXTENSOES) and not f.startswith('.')
    )
    feitos = pulados = erros = 0
    for nome in arquivos:
        # o nome de saída guarda o nome original inteiro, extensão incluída:
        # existem fotos com o mesmo nome-base em formatos diferentes
        # ("Gris Bidaya.png" e "Gris Bidaya.jpg"), e trocar a extensão faria
        # uma sobrescrever a outra — a etiqueta sairia com o frasco errado.
        saida = os.path.join(DESTINO, nome + '.jpg')
        if os.path.exists(saida) and not refazer:
            pulados += 1
            continue
        try:
            fundir(os.path.join(ORIGEM, nome), saida)
            feitos += 1
        except Exception as e:
            erros += 1
            print(f'  ! {nome}: {e}')

    print(f'fotos na origem : {len(arquivos)}')
    print(f'geradas         : {feitos}')
    print(f'já existiam     : {pulados}')
    if erros:
        print(f'com erro        : {erros}')
    print(f'destino         : {DESTINO}')


if __name__ == '__main__':
    main()
