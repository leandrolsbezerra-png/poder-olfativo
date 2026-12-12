#!/usr/bin/env python3
"""
Lote de perfumes mandados em 12/12/2026.

    Tiziana Terenzi  Kirkè   .../Tiziana-Terenzi/Kirke-32172.html

Rodar no PythonAnywhere:
    cd ~/poder-olfativo && python add_lote_12dez.py --teste
    cd ~/poder-olfativo && python add_lote_12dez.py

Pode rodar quantas vezes quiser: o que ja esta cadastrado e pulado. O motor
mora no cadastrar_lote.py; aqui so a lista do dia.

A foto ja vem no repositorio, baixada no Mac do CDN do Fragrantica (o
PythonAnywhere gratuito nao alcanca o fimgs.net), junto com a versao de fundo
creme em static/perfume_photos_arco/, que e a que a etiqueta usa.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cadastrar_lote import cadastrar

LOTE = 'Etiquetas 12/12/2026'

# (marca, nome, concentracao, genero, estilo, ano, arquivo da foto)
#
# Nome com acento de proposito: o proprio frasco imprime 'Kirkè', e e assim
# que o Fragrantica titula a pagina. A URL escreve 'Kirke' so porque endereco
# nao leva acento.
#
# Concentracao: nem a pagina nem a foto do frasco dizem. Toda a colecao Luna
# da Tiziana Terenzi, que e onde esse mora, e vendida como extrait de parfum
# — entrou nesse padrao. Confira o rotulo da caixa antes da grafica.
#
# Estilo Nicho: casa italiana independente, distribuicao fechada, preco de
# nicho. A marca tambem entrou na tabela do classificar_estilos.py, pra nao
# voltar pro estilo errado quando aquele script rodar.
PERFUMES = [
    ("Tiziana Terenzi", "Kirkè", "Extrait", "Unissex", "Nicho", 2015,
     "Kirkè Tiziana Terenzi.jpg"),
]


if __name__ == '__main__':
    cadastrar(PERFUMES, LOTE, dry='--teste' in sys.argv)
