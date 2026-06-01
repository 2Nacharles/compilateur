import re

MOTS_CLES = {
    'program', 'var', 'integer', 'begin', 'end',
    'if', 'then', 'else', 'while', 'do'
}

SPEC_TOKENS = [
    ('AFFECTATION',     r':='),
    ('OP_RELATIONNEL',  r'<=|>=|<>|=|<|>'),
    ('OP_ARITHMETIQUE', r'[+\-*/]'),
    ('SEPARATEUR',      r'[;,.\(\)]'),
    ('DELIMITEUR',      r':'),
    ('NOMBRE',          r'\d+'),
    ('IDENTIFIANT',     r'[A-Za-z_][A-Za-z0-9_]*'),
    ('ESPACE',          r'[ \t\r\n]+'),
    ('ERREUR',          r'.'),
]

class ErreurLexicale(Exception):
    pass

def analyse_lexicale(code_source):
    regex = '|'.join(f'(?P<{nom}>{expr})' for nom, expr in SPEC_TOKENS)
    jetons = []

    for mo in re.finditer(regex, code_source):
        type_jeton = mo.lastgroup
        valeur = mo.group()

        if type_jeton == 'ESPACE':
            continue
        elif type_jeton == 'IDENTIFIANT':
            if valeur in MOTS_CLES:
                jetons.append(('MOT_CLE', valeur))
            else:
                jetons.append(('IDENTIFIANT', valeur))
        elif type_jeton == 'ERREUR':
            raise ErreurLexicale(f"Caractere inattendu: '{valeur}'")
        else:
            jetons.append((type_jeton, valeur))

    return jetons

#   exécution directe 

if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python lexer.py <fichier_pascal>")
        sys.exit(1)

    fichier_pascal = sys.argv[1]

    try:
        with open(fichier_pascal, 'r', encoding='utf-8') as f:
            code = f.read()
    except FileNotFoundError:
        print(f"Erreur : fichier '{fichier_pascal}' introuvable.")
        sys.exit(1)

    try:
        tokens = analyse_lexicale(code)
        print("Liste des tokens :")
        for ttype, val in tokens:
            print(f"{ttype:15} : {val}")
    except ErreurLexicale as e:
        print("Erreur lexicale détectée :", e)