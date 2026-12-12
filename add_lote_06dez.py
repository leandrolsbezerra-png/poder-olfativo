#!/usr/bin/env python3
"""
Lote de perfumes mandados em 06/12/2026.

    Khadlaj         Shiyaaka Snow            .../Khadlaj-Perfumes/Shiyaaka-Snow-119252.html
    Khadlaj         Shiyaaka Sky             .../Khadlaj-Perfumes/Shiyaaka-Sky-137096.html
    Arabiyat Prest. Mahd Al Dhahab           .../Arabiyat-Prestige/Mahd-Al-Dhahab-107083.html
    Arabiyat Prest. Mahd Al Dhahab Extrait   .../Arabiyat-Prestige/Mahd-Al-Dhahab-Extrait-145037.html

Rodar no PythonAnywhere:
    cd ~/poder-olfativo && python add_lote_06dez.py --teste
    cd ~/poder-olfativo && python add_lote_06dez.py

Pode rodar quantas vezes quiser: o que ja esta cadastrado e pulado, e quando
sobra duvida o item NAO entra — e avisado pra conferencia a mao. O motor
mora no cadastrar_lote.py; aqui so a lista do dia.

As fotos ja vem no repositorio, baixadas no Mac do CDN do Fragrantica (o
PythonAnywhere gratuito nao alcanca o fimgs.net), junto com a versao de fundo
creme em static/perfume_photos_arco/, que e a que a etiqueta usa.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cadastrar_lote import cadastrar

LOTE = 'Etiquetas 06/12/2026'

# (marca, nome, concentracao, genero, estilo, ano, arquivo da foto)
#
# Concentracao, na ordem em que foi decidida:
#   Shiyaaka Sky          : o Fragrantica classifica como Colonia (EDC).
#   Mahd Al Dhahab Extrait: 'EXTRAIT DE PARFUM' impresso no proprio frasco.
#   Os outros dois        : nem a pagina nem o frasco dizem; entram no padrao
#                           da linha (EDP).
PERFUMES = [
    ("Khadlaj",           "Shiyaaka Snow",          "EDP",     "Unissex",   "Árabe", 2025,
     "Shiyaaka Snow Khadlaj.jpg"),
    ("Khadlaj",           "Shiyaaka Sky",           "EDC",     "Masculino", "Árabe", 2026,
     "Shiyaaka Sky Khadlaj.jpg"),
    ("Arabiyat Prestige", "Mahd Al Dhahab",         "EDP",     "Unissex",   "Árabe", 2025,
     "Mahd Al Dhahab Arabiyat Prestige.jpg"),
    ("Arabiyat Prestige", "Mahd Al Dhahab Extrait", "Extrait", "Unissex",   "Árabe", 2026,
     "Mahd Al Dhahab Extrait Arabiyat Prestige.jpg"),
]


if __name__ == '__main__':
    cadastrar(PERFUMES, LOTE, dry='--teste' in sys.argv)
