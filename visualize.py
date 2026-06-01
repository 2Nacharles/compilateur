import json

def ast_en_ascii(noeud, indent=''):
    if not isinstance(noeud, tuple) or len(noeud) != 2:
        return f"{indent}{noeud}"

    etiquette, contenu = noeud

    # Si contenu n'est pas un dict, c'est une feuille simple
    if not isinstance(contenu, dict):
        return f"{indent}{etiquette}: {contenu}"

    lignes = [f"{indent}{etiquette}"]
    for cle, val in contenu.items():
        if isinstance(val, tuple) and isinstance(val[0], str):
            lignes.append(f"{indent}├─ {cle}:")
            lignes.extend(ast_en_ascii(val, indent + "│  ").splitlines())
        elif isinstance(val, list):
            lignes.append(f"{indent}├─ {cle}:")
            for item in val:
                lignes.extend(ast_en_ascii(item, indent + "│  ").splitlines())
        else:
            lignes.append(f"{indent}├─ {cle}: {val}")
    return "\n".join(lignes)

def ast_en_dot(noeud):
    compteur = {'n': 0}
    lignes = ["digraph AST {", "  node [shape=box, fontsize=11];"]

    def nouvel_id():
        compteur['n'] += 1
        return f"n{compteur['n']}"

    def ajouter_noeud(id_noeud, libelle):
        libelle_sûr = str(libelle).replace('"', '\\"')
        lignes.append(f'  {id_noeud} [label="{libelle_sûr}"];')

    def marche(node):
        if not isinstance(node, tuple) or len(node) != 2:
            feuille_id = nouvel_id()
            ajouter_noeud(feuille_id, str(node))
            return feuille_id

        etiquette, contenu = node

        # Si contenu n'est pas un dict, c'est une feuille simple
        if not isinstance(contenu, dict):
            moi = nouvel_id()
            ajouter_noeud(moi, f"{etiquette}: {contenu}")
            return moi

        moi = nouvel_id()
        ajouter_noeud(moi, etiquette)

        for cle, val in contenu.items():
            id_cle = nouvel_id()
            ajouter_noeud(id_cle, cle)
            lignes.append(f"  {moi} -> {id_cle};")

            if isinstance(val, tuple) and isinstance(val[0], str):
                enfant_id = marche(val)
                lignes.append(f"  {id_cle} -> {enfant_id};")
            elif isinstance(val, list):
                id_liste = nouvel_id()
                ajouter_noeud(id_liste, "liste")
                lignes.append(f"  {id_cle} -> {id_liste};")
                for item in val:
                    enfant_id = marche(item)
                    lignes.append(f"  {id_liste} -> {enfant_id};")
            else:
                feuille_id = nouvel_id()
                ajouter_noeud(feuille_id, str(val))
                lignes.append(f"  {id_cle} -> {feuille_id};")
        return moi

    marche(noeud)
    lignes.append("}")
    return "\n".join(lignes)

def ast_en_json(noeud, indent=2):
    def convert(node):
        if not isinstance(node, tuple) or len(node) != 2:
            return node

        etiquette, contenu = node

        # Si contenu n'est pas un dict, c'est une feuille simple
        if not isinstance(contenu, dict):
            return {etiquette: contenu}

        conv = {}
        for k, v in contenu.items():
            if isinstance(v, tuple) and isinstance(v[0], str):
                conv[k] = convert(v)
            elif isinstance(v, list):
                conv[k] = [convert(item) for item in v]
            else:
                conv[k] = v
        return {"noeud": etiquette, "contenu": conv}

    return json.dumps(convert(noeud), ensure_ascii=False, indent=indent)



# --- Fonction unique ---
def visualize_ast(ast):
    print("\n--- Représentation ASCII ---")
    print(ast_en_ascii(ast))

    print("\n--- Représentation DOT ---")
    print(ast_en_dot(ast))

    print("\n--- Représentation JSON ---")
    print(ast_en_json(ast))
