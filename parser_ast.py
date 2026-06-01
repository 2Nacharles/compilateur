
from lexer import analyse_lexicale, ErreurLexicale
from visualize import ast_en_ascii, ast_en_dot, ast_en_json
class ErreurSyntaxique(Exception):
    pass

class AnalyseurSyntaxique:
    def __init__(self, jetons):
        self.jetons = jetons
        self.i = 0

    def courant(self):
        return self.jetons[self.i] if self.i < len(self.jetons) else ('EOF', 'EOF')

    def consommer(self, type_attendu, valeur_attendue=None):
        type_actuel, val_actuelle = self.courant()
        if type_actuel != type_attendu:
            raise ErreurSyntaxique(f"Attendu {type_attendu}, obtenu {type_actuel}")
        if valeur_attendue and val_actuelle != valeur_attendue:
            raise ErreurSyntaxique(f"Attendu '{valeur_attendue}', obtenu '{val_actuelle}'")
        self.i += 1
        return val_actuelle

    def voir(self, type_attendu, valeur_attendue=None):
        type_actuel, val_actuelle = self.courant()
        if type_actuel != type_attendu:
            return False
        if valeur_attendue and val_actuelle != valeur_attendue:
            return False
        return True

    #  Grammaire 
    def programme(self):
        self.consommer('MOT_CLE', 'program')
        nom = self.consommer('IDENTIFIANT')
        self.consommer('SEPARATEUR', ';')
        bloc = self.bloc()
        self.consommer('SEPARATEUR', '.')
        return ('Programme', {'nom': nom, 'bloc': bloc})

    def bloc(self):
        declarations = self.declarations()
        self.consommer('MOT_CLE', 'begin')
        instructions = self.liste_instructions()
        self.consommer('MOT_CLE', 'end')
        return ('Bloc', {'declarations': declarations, 'instructions': instructions})

    def declarations(self):
        if self.voir('MOT_CLE', 'var'):
            self.consommer('MOT_CLE', 'var')
            return self.liste_decl_var()
        return []

    def liste_decl_var(self):
        items = [self.decl_var()]
        while self.voir('SEPARATEUR', ';'):
            self.consommer('SEPARATEUR', ';')
            items.append(self.decl_var())
        return items

    def decl_var(self):
        noms = [self.consommer('IDENTIFIANT')]
        while self.voir('SEPARATEUR', ','):
            self.consommer('SEPARATEUR', ',')
            noms.append(self.consommer('IDENTIFIANT'))
        self.consommer('DELIMITEUR', ':')
        self.consommer('MOT_CLE', 'integer')
        return ('DeclarationVariable', {'noms': noms})

    def liste_instructions(self):
        items = [self.instruction()]
        while self.voir('SEPARATEUR', ';'):
            self.consommer('SEPARATEUR', ';')
            items.append(self.instruction())
        return items

    def instruction(self):
        if self.voir('IDENTIFIANT'):
            cible = self.consommer('IDENTIFIANT')
            self.consommer('AFFECTATION')
            expr = self.expression()
            return ('Affectation', {'cible': cible, 'expr': expr})
        raise ErreurSyntaxique("Instruction invalide")

    def expression(self):
        gauche = self.terme()
        while self.voir('OP_ARITHMETIQUE') and self.courant()[1] in ['+', '-']:
            op = self.consommer('OP_ARITHMETIQUE')
            droite = self.terme()
            gauche = ('BinOp', {'op': op, 'gauche': gauche, 'droite': droite})
        return gauche

    def terme(self):
        gauche = self.facteur()
        while self.voir('OP_ARITHMETIQUE') and self.courant()[1] in ['*', '/']:
            op = self.consommer('OP_ARITHMETIQUE')
            droite = self.facteur()
            gauche = ('BinOp', {'op': op, 'gauche': gauche, 'droite': droite})
        return gauche

    def facteur(self):
        if self.voir('IDENTIFIANT'):
            return ('Ident', self.consommer('IDENTIFIANT'))
        if self.voir('NOMBRE'):
            return ('Nombre', int(self.consommer('NOMBRE')))
        raise ErreurSyntaxique("Facteur invalide")


# Fonction pour le main général et autres utilisations
def construire_ast(code_source):
    """
    Analyse lexicale + syntaxique et retourne l'AST.
    """
    jetons = analyse_lexicale(code_source)
    return AnalyseurSyntaxique(jetons).programme()


# exécution directe 
if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python parser.py <fichier_pascal>")
        sys.exit(1)

    fichier_pascal = sys.argv[1]

    try:
        with open(fichier_pascal, 'r', encoding='utf-8') as f:
            code = f.read()
    except FileNotFoundError:
        print(f"Erreur : fichier '{fichier_pascal}' introuvable.")
        sys.exit(1)

    try:
        # Étape 1 : Lexeur
        from lexer import ErreurLexicale
        jetons = analyse_lexicale(code)
        print("\n--- Tokens générés ---")
        for ttype, val in jetons:
            print(f"{ttype:15} : {val}")

        # Étape 2 : Parseur
        ast = construire_ast(code)
        print("\nAST généré avec succès :")
        print(ast)
   
        print("\n--- Représentation ASCII ---")
        print(ast_en_ascii(ast))

        print("\n--- Représentation DOT ---")
        print(ast_en_dot(ast))

        print("\n--- Représentation JSON ---")
        print(ast_en_json(ast))

    except ErreurLexicale as e:
        print("Erreur lexicale :", e)
    except ErreurSyntaxique as e:
        print("Erreur syntaxique :", e)
    
