"""
Lote de etiquetas de 01/12/2026: a lista escrita a mao mais os links do
Fragrantica mandados no mesmo dia.

Campos: (frag_id, marca, nome, concentracao, genero, estilo, revisar)

- frag_id      : ID do perfume no Fragrantica, tirado da propria URL. E o que
                 baixa a foto (https://fimgs.net/mdimg/perfume/375x500.<id>.jpg).
                 Vazio = nao tem pagina no Fragrantica; entra sem foto.
- nome         : o que vai impresso na etiqueta. Sem repetir a marca, que a
                 etiqueta ja imprime em cima ("Versace / Pour Homme").
- concentracao : o Fragrantica nao expoe esse campo. Foi tirada, nesta ordem:
                 1) do proprio nome/URL ("...-Extrait-de-Parfum-110848");
                 2) do texto impresso na foto do frasco (foi assim que se
                    separou os dois 'Vanilla Powder' da Matiere Premiere:
                    o 84933 e Eau de Parfum e o 112581 e Extrait de Parfum);
                 3) nao aparecendo em nenhum dos dois, o padrao da linha
                    (quase sempre EDP) com revisar=True.
- revisar      : True = conferir antes de mandar pra grafica.
                 Lista: python relatorio_revisao.py

Tres itens vieram de link que nao e do Fragrantica (Opulent Milano, Bidaya
Be Jealous e Bidaya Fluffy Pink). Entram cadastrados e sem foto — a foto
precisa ser posta a mao na pagina do perfume.
"""

LOTE = 'Etiquetas 01/12/2026'

PERFUMES = [
    # ─────────────── Da lista escrita a mao (o que nao se repete nos links) ───────────────
    ("106403", "Montblanc",              "Explorer Extreme",               "EDP",        "Masculino", "Design", False),
    ("136922", "Rasasi",                 "Hawas Chrome",                   "EDP",        "Masculino", "Árabe",  True),
    ("132097", "Lattafa",                "Jouri",                          "EDP",        "Feminino",  "Árabe",  True),
    ("103462", "Rabanne",                "Invictus Victory Absolu",        "Parfum",     "Masculino", "Design", True),
    ("2318",   "Versace",                "Pour Homme",                     "EDT",        "Masculino", "Design", False),
    ("126364", "Carolina Herrera",       "212 Men Parfum",                 "Parfum",     "Masculino", "Design", False),
    ("42260",  "Initio Parfums Privés",  "Side Effect",                    "EDP",        "Unissex",   "Design", False),

    # ─────────────── Os que voce confirmou ───────────────
    ("113967", "Orientica",              "Imperial Jade",                  "EDP",        "Unissex",   "Árabe",  True),
    ("136860", "Rasasi",                 "Emir Noir",                      "EDP",        "Masculino", "Árabe",  True),
    ("306",    "Carolina Herrera",       "212 Sexy",                       "EDP",        "Feminino",  "Design", False),
    ("122212", "Jean Paul Gaultier",     "Le Male In Blue",                "EDT",        "Masculino", "Design", True),
    ("88836",  "Jean Paul Gaultier",     "Le Beau Paradise Garden",        "EDT",        "Masculino", "Design", False),
    ("136865", "Rasasi",                 "Murade",                         "EDP",        "Unissex",   "Árabe",  True),

    # ─────────────── Rasasi ───────────────
    ("136863", "Rasasi",                 "Faraya",                         "EDP",        "Unissex",   "Árabe",  True),
    ("136867", "Rasasi",                 "Jbeil",                          "EDP",        "Unissex",   "Árabe",  True),
    ("140000", "Rasasi",                 "Hawas Private Luceo",            "EDP",        "Unissex",   "Árabe",  True),
    ("139998", "Rasasi",                 "Hawas Private Dulce",            "EDP",        "Unissex",   "Árabe",  True),
    ("139999", "Rasasi",                 "Hawas Private Terra",            "EDP",        "Unissex",   "Árabe",  True),
    ("144189", "Rasasi",                 "Hawas Ice Freeze",               "EDP",        "Masculino", "Árabe",  True),
    ("89050",  "Rasasi",                 "Hawas Ice",                      "EDP",        "Masculino", "Árabe",  False),
    ("46890",  "Rasasi",                 "Hawas for Him",                  "EDP",        "Masculino", "Árabe",  False),
    ("108054", "Rasasi",                 "Hawas Tropical",                 "EDP",        "Masculino", "Árabe",  True),
    ("101665", "Rasasi",                 "Hawas Fire",                     "EDP",        "Masculino", "Árabe",  False),
    ("110808", "Rasasi",                 "Hawas Elixir",                   "EDP",        "Masculino", "Árabe",  True),
    ("112707", "Rasasi",                 "Hawas Malibu",                   "EDP",        "Masculino", "Árabe",  True),
    ("134749", "Rasasi",                 "Hawas Highness",                 "EDP",        "Masculino", "Árabe",  True),
    ("130938", "Rasasi",                 "Hawas Thunder",                  "EDP",        "Masculino", "Árabe",  True),
    ("113190", "Rasasi",                 "Hawas Diva",                     "EDP",        "Feminino",  "Árabe",  True),
    ("112309", "Rasasi",                 "Hawas Atlantis",                 "EDP",        "Masculino", "Árabe",  True),
    ("136382", "Rasasi",                 "Hawas Sapphire",                 "EDP",        "Masculino", "Árabe",  True),
    ("123217", "Rasasi",                 "Hawas London",                   "EDP",        "Masculino", "Árabe",  True),
    ("134748", "Rasasi",                 "Hawas Overdose",                 "EDP",        "Masculino", "Árabe",  True),

    # ─────────────── Orientica ───────────────
    ("113968", "Orientica",              "Nardo Oud",                      "EDP",        "Unissex",   "Árabe",  True),
    ("124215", "Orientica",              "Monarch",                        "EDP",        "Unissex",   "Árabe",  True),
    ("128069", "Orientica",              "Crown",                          "EDP",        "Unissex",   "Árabe",  True),

    # ─────────────── Maison Asrar ───────────────
    ("123585", "Maison Asrar",           "III Thriller",                   "EDP",        "Unissex",   "Árabe",  True),
    ("101562", "Maison Asrar",           "Vanilla Voyage",                 "EDP",        "Unissex",   "Árabe",  True),
    ("143646", "Maison Asrar",           "Ameer",                          "EDP",        "Masculino", "Árabe",  True),
    ("115637", "Maison Asrar",           "Faris Al Arab",                  "EDP",        "Masculino", "Árabe",  True),
    ("121661", "Maison Asrar",           "Vanguard",                       "EDP",        "Masculino", "Árabe",  True),
    ("87199",  "Maison Asrar",           "Treasure",                       "EDP",        "Unissex",   "Árabe",  True),

    # ─────────────── Lattafa ───────────────
    ("136650", "Lattafa",                "Fahad",                          "EDP",        "Masculino", "Árabe",  True),
    ("119987", "Lattafa",                "Musamam Black Intense",          "EDP",        "Unissex",   "Árabe",  True),
    ("92423",  "Lattafa",                "Art of Arabia I",                "EDP",        "Unissex",   "Árabe",  True),
    ("146528", "Lattafa",                "Asad Polar",                     "EDP",        "Masculino", "Árabe",  True),
    ("143928", "Lattafa",                "Khamrah Mira",                   "EDP",        "Feminino",  "Árabe",  True),
    ("",       "Lattafa",                "Opulent Milano",                 "EDP",        "Unissex",   "Árabe",  True),

    # ─────────────── Arabiyat Prestige ───────────────
    ("107084", "Arabiyat Prestige",      "Marwa",                          "EDP",        "Feminino",  "Árabe",  True),
    ("142642", "Arabiyat Prestige",      "Marwa Extrait",                  "Extrait",    "Feminino",  "Árabe",  False),
    ("125403", "Arabiyat Prestige",      "Bamboo Reflection",              "EDP",        "Unissex",   "Árabe",  True),

    # ─────────────── Armaf ───────────────
    ("112771", "Armaf",                  "Christian Provenzano I",         "EDP",        "Unissex",   "Árabe",  True),
    ("112772", "Armaf",                  "Christian Provenzano II",        "EDP",        "Unissex",   "Árabe",  True),
    ("112773", "Armaf",                  "Christian Provenzano III",       "EDP",        "Unissex",   "Árabe",  True),
    ("112774", "Armaf",                  "Christian Provenzano IV",        "EDP",        "Unissex",   "Árabe",  True),
    ("93271",  "Armaf",                  "Private Key To My Soul",         "EDP",        "Unissex",   "Árabe",  True),
    ("98715",  "Armaf",                  "Infinity For Men",               "EDP",        "Masculino", "Árabe",  True),
    ("98716",  "Armaf",                  "Infinity For Women",             "EDP",        "Feminino",  "Árabe",  True),

    # ─────────────── Afnan ───────────────
    ("70706",  "Afnan",                  "9am",                            "EDP",        "Masculino", "Árabe",  False),
    ("106835", "Afnan",                  "Rare Reef",                      "EDP",        "Unissex",   "Árabe",  True),

    # ─────────────── French Avenue ───────────────
    ("116876", "French Avenue",          "Amber Empire",                   "EDP",        "Unissex",   "Árabe",  True),
    ("118019", "French Avenue",          "Safari Breeze",                  "EDP",        "Unissex",   "Árabe",  True),
    ("125036", "French Avenue",          "Ripple",                         "EDP",        "Unissex",   "Árabe",  True),

    # ─────────────── Rayhaan ───────────────
    ("116731", "Rayhaan",                "Nocturno",                       "EDP",        "Masculino", "Árabe",  True),
    ("132522", "Rayhaan",                "Nocturno Elixir",                "EDP",        "Masculino", "Árabe",  True),

    # ─────────────── Outras casas arabes ───────────────
    ("118092", "Nusuk",                  "Falak",                          "EDP",        "Unissex",   "Árabe",  True),
    ("102362", "Khadlaj",                "Island",                         "EDP",        "Unissex",   "Árabe",  True),
    ("139934", "Bidaya",                 "Vanilla P*rn",                   "EDP",        "Unissex",   "Árabe",  False),
    ("",       "Bidaya",                 "Be Jealous",                     "EDP",        "Unissex",   "Árabe",  True),
    ("",       "Bidaya",                 "Fluffy Pink",                    "EDP",        "Feminino",  "Árabe",  True),
    ("121138", "Mykonos",                "Utopia",                         "Extrait",    "Unissex",   "Árabe",  False),
    ("129171", "Imperial Parfums",       "Santorini",                      "EDP",        "Unissex",   "Árabe",  True),

    # ─────────────── Design / nicho ───────────────
    ("91357",  "Mes Bisous",             "A Wondrous Flight",              "EDP",        "Unissex",   "Design", True),
    ("97879",  "Byredo",                 "Mojave Ghost Absolu",            "Parfum",     "Unissex",   "Design", True),
    ("31931",  "Byredo",                 "Rose Of No Man's Land",          "EDP",        "Unissex",   "Design", False),
    ("108422", "Byredo",                 "Rose Of No Man's Land Absolu",   "Parfum",     "Unissex",   "Design", True),
    ("81895",  "Goldfield & Banks",      "Ingenious Ginger",               "Parfum",     "Unissex",   "Design", True),
    ("57038",  "BDK Parfums",            "Gris Charnel",                   "EDP",        "Unissex",   "Design", False),
    ("73645",  "BDK Parfums",            "Gris Charnel Extrait",           "Extrait",    "Unissex",   "Design", False),
    ("51468",  "BDK Parfums",            "Rouge Smoking",                  "EDP",        "Feminino",  "Design", False),
    ("98696",  "BDK Parfums",            "Rouge Smoking Extrait",          "Extrait",    "Feminino",  "Design", False),
    ("104764", "BDK Parfums",            "Impadia",                        "EDP",        "Unissex",   "Design", True),
    ("61519",  "Mugler",                 "Angel Nova",                     "EDP",        "Feminino",  "Design", False),
    ("132382", "Lacoste",                "L.12.12 Bleu",                   "EDT",        "Masculino", "Design", True),
    ("80245",  "Argos",                  "Adonis Awakens",                 "EDP",        "Masculino", "Design", True),
    ("110848", "Ex Nihilo",              "Blue Talisman Extrait",          "Extrait",    "Unissex",   "Design", False),
    ("56273",  "Parfums de Marly",       "Sedley",                         "EDP",        "Unissex",   "Design", False),
    ("62101",  "Parfums de Marly",       "Greenley",                       "EDP",        "Masculino", "Design", False),
    ("70776",  "Parfums de Marly",       "Haltane",                        "EDP",        "Masculino", "Design", False),
    ("20541",  "Maison Margiela",        "Replica Jazz Club",              "EDT",        "Masculino", "Design", False),
    ("46663",  "Mancera",                "Red Tobacco",                    "EDP",        "Unissex",   "Design", False),
    ("54885",  "Mancera",                "Instant Crush",                  "EDP",        "Unissex",   "Design", False),
    ("15210",  "Mancera",                "Roses Vanille",                  "EDP",        "Feminino",  "Design", False),
    ("104247", "Mancera",                "Xplicit Vanilla",                "EDP",        "Unissex",   "Design", True),
    ("92114",  "Michael Kors",           "Pour Homme",                     "EDT",        "Masculino", "Design", True),
    ("81490",  "Sospiro Perfumes",       "Dolce Melodia",                  "EDP",        "Unissex",   "Design", True),
    ("70388",  "Nishane",                "Favonius",                       "Extrait",    "Unissex",   "Design", False),
    ("102273", "Gritti",                 "Pomelo Assoluto",                "EDP",        "Unissex",   "Design", True),
    # a placa do frasco diz 'Gritti Prive', linha que e Extrait — mas a
    # concentracao nao esta impressa, entao vale conferir na caixa
    ("63736",  "Gritti",                 "Rialto",                         "Extrait",    "Unissex",   "Design", True),
    ("104538", "Xerjoff",                "Duran Duran NeoRio",             "EDP",        "Unissex",   "Design", True),
    ("118749", "Xerjoff",                "Torino25",                       "EDP",        "Unissex",   "Design", False),
    ("55156",  "Xerjoff",                "Accento",                        "EDP",        "Unissex",   "Design", False),
    ("52432",  "Casamorati 1888",        "Mefisto Gentiluomo",             "EDP",        "Masculino", "Design", False),
    ("15555",  "Casamorati 1888",        "Dama Bianca",                    "EDP",        "Feminino",  "Design", False),
    ("84547",  "Gucci",                  "Guilty Elixir pour Homme",       "Elixir",     "Masculino", "Design", False),
    ("30989",  "Initio Parfums Privés",  "Absolute Aphrodisiac",           "EDP",        "Unissex",   "Design", False),
    ("31383",  "Memo Paris",             "African Leather",                "EDP",        "Unissex",   "Design", False),
    ("129899", "Aurora Scents",          "Dancing in Snowfall",            "EDP",        "Unissex",   "Design", True),
    ("126541", "Montblanc",              "Legend Elixir",                  "EDP",        "Masculino", "Design", True),
    ("81839",  "Roja Parfums",           "Elysium Pour Homme Eau Intense", "Eau Intense", "Masculino", "Design", False),
    ("84933",  "Matière Première",       "Vanilla Powder",                 "EDP",        "Unissex",   "Design", False),
    ("112581", "Matière Première",       "Vanilla Powder",                 "Extrait",    "Unissex",   "Design", False),
    ("73429",  "Kajal",                  "Almaz",                          "EDP",        "Unissex",   "Design", False),
]


def nome_foto(marca, nome, concentracao):
    """Nome do arquivo da foto, na convencao do sistema: '<Nome> <Marca>.jpg'.

    Quando a mesma marca tem dois perfumes com o mesmo nome (os dois
    'Vanilla Powder' da Matiere Premiere), a concentracao entra no nome do
    arquivo — senao um sobrescreveria a foto do outro e a etiqueta sairia
    com o frasco errado.
    """
    colide = sum(1 for p in PERFUMES if p[1] == marca and p[2] == nome) > 1
    base = f"{nome} {marca} {concentracao}" if colide else f"{nome} {marca}"
    return base.replace('/', '-') + '.jpg'
