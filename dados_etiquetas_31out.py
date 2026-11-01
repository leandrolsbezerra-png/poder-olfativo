"""
Lote "Novas Etiquetas 31/10/2026" — 17 perfumes.

Campos: (frag_id, marca, nome, concentracao, genero, estilo, revisar)

Concentracao: o Fragrantica nao tem esse campo. Foi lida no texto impresso na
foto do frasco sempre que possivel (foi assim que se viu que Riiffs Momento e
Extrait, nao EDP). Onde o frasco nao diz, usou-se o padrao da linha e marcou-se
revisar=True.

frag_id "amazonica" nao vem do Fragrantica: a foto veio da loja
thekingofparfums.com.br, unica fonte que o Leandro mandou para esse.
"""

PERFUMES = [
    # ───────────────────────────────── Design ─────────────────────────────────
    ("607",    "Chanel",          "Allure Homme Sport",                          "EDT",     "Masculino", "Design", False),
    ("15555",  "Casamorati 1888", "Dama Bianca",                                 "EDP",     "Feminino",  "Design", False),
    ("64501",  "Giorgio Armani",  "Stronger With You Absolutely", "Parfum",  "Masculino", "Design", True),
    ("123070", "Giorgio Armani",  "Stronger With You Powerfully", "EDP",     "Masculino", "Design", True),
    ("100895", "Giorgio Armani",  "Stronger With You Parfum",     "Parfum",  "Masculino", "Design", False),

    # ───────────────────────────────── Árabes ─────────────────────────────────
    ("138578", "Rayhaan",         "Nava Sol",                                    "EDP",     "Unissex",   "Árabe",  True),
    ("145035", "Rayhaan",         "Equinox",                                     "EDP",     "Unissex",   "Árabe",  True),
    ("143352", "Rayhaan",         "Vantage",                                     "EDP",     "Masculino", "Árabe",  True),
    ("145754", "Rayhaan",         "Vanilla Vibe",                                "EDP",     "Unissex",   "Árabe",  True),
    ("amazonica", "Rayhaan",      "Amazonica",                                   "EDP",     "Unissex",   "Árabe",  True),
    ("103346", "Riiffs",          "Momento",                                     "Extrait", "Unissex",   "Árabe",  False),
    ("68271",  "Afnan",           "Supremacy Not Only Intense",                  "EDP",     "Masculino", "Árabe",  True),
    ("87199",  "Maison Asrar",    "Treasure",                                    "EDP",     "Unissex",   "Árabe",  True),
    ("93473",  "Aurora Scents",   "Habanera Black",                              "EDP",     "Masculino", "Árabe",  False),
    ("88618",  "Aurora Scents",   "In The Nowhere Land",                         "EDP",     "Unissex",   "Árabe",  False),
    ("78001",  "Orientica",       "Royal Bleu",                                  "EDP",     "Masculino", "Árabe",  True),
    ("89761",  "Lattafa",         "Emeer",                                       "EDP",     "Unissex",   "Árabe",  True),
]

LOTE = "Novas Etiquetas 31/10/2026"


def nome_foto(marca, nome, concentracao):
    """Nome do arquivo da foto: '<Nome> <Marca>.jpg'. Se a mesma marca+nome
    existir em duas concentracoes, a concentracao entra para nao colidir."""
    colide = sum(1 for p in PERFUMES if p[1] == marca and p[2] == nome) > 1
    base = f"{nome} {marca} {concentracao}" if colide else f"{nome} {marca}"
    return base.replace('/', '-') + '.jpg'
