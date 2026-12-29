# Répartition des tâches

Nous sommes 4. Chacun fait **une tâche**, avec **son propre compte GitHub**, puis ouvre une **pull request**
(une demande de fusion). Les tâches touchent des fichiers différents : personne ne gêne personne.

| Tâche | Qui | Ce qu'il faut savoir faire | Installation |
|---|---|---|---|
| [1. Fiches de conseils](#tâche-1--fiches-de-conseils) | … | écrire en français, chercher sur internet | **aucune** (tout sur le site GitHub) |
| [2. Site web : plantes reconnues](#tâche-2--site-web--plantes-reconnues) | … | un peu de HTML / JavaScript | Git + Python |
| [3. API : route `/classes`](#tâche-3--api--route-classes) | … | un peu de Python | Git + Python + dépendances |
| Relecture, fusion, mise en ligne, README « Équipe » | Melizara | — | — |

> Ne modifiez pas `README.md` : Melizara y ajoutera à la fin qui a fait quoi.

**Avant tout** : acceptez l'invitation de collaborateur reçue par e-mail
(ou sur https://github.com/Melizara/plant_detector/invitations).

---

## Tâche 1 : fiches de conseils

**But.** Quand l'appli détecte une maladie, elle donne un conseil. Certains sont trop vagues
(« Traitements antifongiques »). Vous allez les rendre **concrets**.

**Tout se fait sur le site GitHub, rien à installer.**

1. Ouvrez https://github.com/Melizara/plant_detector/blob/master/plant_ai/knowledge.py
2. Cliquez sur le **crayon ✏️** (en haut à droite du fichier) pour le modifier.
3. Trouvez le bloc `CLASSES = {`. Chaque ligne ressemble à :
   ```python
   "tomato late blight": ("Mildiou", "Plein soleil", "Sol bien drainé", "Arrosage modéré", "Traitements antifongiques"),
   ```
   Le **dernier texte** est le conseil d'entretien. C'est **lui** que vous réécrivez.
4. Faites-le pour **les maladies** : toutes les lignes dont le nom **ne finit pas** par `healthy`
   (il y en a 26). Cherchez chaque maladie sur un site fiable (ephytia.inrae.fr, chambres d'agriculture…).
   Exemple de bon conseil :
   ```python
   "Retirer les feuilles atteintes (pas au compost), arroser au pied, bouillie bordelaise par temps humide"
   ```
   **Règles :** une phrase courte · gardez les guillemets `"` et la virgule de fin · ne touchez pas au nom
   en anglais (`"tomato late blight"`) · si votre texte contient une apostrophe, c'est OK (`l'humidité`).
5. Faites des **enregistrements réguliers** (par exemple toutes les 5 maladies) : bouton vert
   **Commit changes…** → la première fois, choisissez **Create a new branch** (nom : `fiches-conseils`)
   → **Propose changes**. Les fois suivantes, modifiez le fichier **sur votre branche** `fiches-conseils`
   et faites **Commit directly to the fiches-conseils branch**.
6. À la fin : **Create pull request**. Dans la description, **listez vos sources** (un lien par maladie).

**Vérifier.** Relisez votre pull request (onglet **Files changed**) : chaque ligne modifiée doit garder ses
guillemets et sa virgule. Melizara lancera les tests avant de fusionner et vous dira s'il manque quelque chose.

---

## Tâche 2 : site web : plantes reconnues

**But.** Sur le site (https://huggingface.co/spaces/Melizara/plant-detector), un visiteur ne sait pas quelles
plantes il peut photographier. Vous ajoutez **la liste des plantes reconnues** et un bouton
**« Analyser une autre photo »**.

### Préparer (une seule fois)

```bash
git config --global user.name "Prénom Nom"
git config --global user.email "votre-email-github@exemple.com"   # l'e-mail de VOTRE compte GitHub
git clone https://github.com/Melizara/plant_detector.git
cd plant_detector
git checkout -b site-plantes
```

> L'e-mail doit être celui de votre compte GitHub (Settings → Emails), sinon vous n'apparaîtrez pas dans
> les contributeurs.

**Voir le site en local** (Python suffit, pas besoin d'installer autre chose) :
```bash
mkdir -p ../site && cp space_static/* ../site/ && cp -r assets samples ../site/
cd ../site && python -m http.server 8000         # puis ouvrir http://localhost:8000
```
Après chaque modification : recopiez `space_static/*` dans `../site/` et rechargez la page (Ctrl+F5).

### Étape A : la liste des plantes

1. Dans `space_static/index.html`, juste **après** la balise `</main>`, ajoutez :
   ```html
   <section class="panel plantes">
     <h2>Plantes reconnues</h2>
     <ul id="plantes"></ul>
   </section>
   ```
2. Dans `space_static/app.js`, ajoutez cette fonction (au-dessus de `function depuisInput`) et
   **complétez la ligne marquée À COMPLÉTER** :
   ```js
   function afficherPlantes() {
     const groupes = {};                       // { "Tomate": ["Mildiou", "Alternariose", …], … }
     for (const c of data.classes) {
       if (!groupes[c.plante]) groupes[c.plante] = [];
       if (!c.saine) groupes[c.plante].push(c.maladie);
     }
     for (const [plante, maladies] of Object.entries(groupes)) {
       const li = document.createElement("li");
       // À COMPLÉTER : mettre dans li.textContent « Tomate : Mildiou, Alternariose, … »
       // et, si maladies est vide, « Soja : feuille saine uniquement »
       $("plantes").append(li);
     }
   }
   ```
3. Dans la fonction `init()`, juste après la ligne `model = m;`, appelez-la : `afficherPlantes();`
4. Dans `space_static/style.css`, donnez un peu d'air à la section (marge, deux colonnes sur grand écran…).

**Vérifier :** 14 plantes s'affichent, la Tomate a 9 maladies.

→ Commit : `git add space_static && git commit -m "Ajoute la liste des plantes reconnues"`

### Étape B : le bouton « Analyser une autre photo »

1. Dans `index.html`, à la fin du bloc `<div id="resultat" hidden>` (juste avant son `</div>`), ajoutez :
   ```html
   <button type="button" id="recommencer" class="bouton">Analyser une autre photo</button>
   ```
2. Dans `app.js`, à la fin du fichier (avant `init();`), ajoutez et **complétez** :
   ```js
   $("recommencer").addEventListener("click", () => {
     // À COMPLÉTER (4 lignes) :
     // - cacher le résultat      ->  $("resultat").hidden = true;
     // - cacher l'aperçu          (élément "apercu")
     // - réafficher la consigne   (élément "consigne")
     // - remettre le message      ->  etat("Modèle prêt. Choisissez une photo.");
   });
   ```

**Vérifier :** cliquez sur un exemple, puis sur le bouton : la page revient comme au départ. Les 4 exemples
donnent toujours le bon diagnostic. Testez aussi en fenêtre étroite (comme un téléphone).

→ Commit, puis envoi :
```bash
git add space_static && git commit -m "Ajoute le bouton Analyser une autre photo"
git push origin site-plantes
```
Sur GitHub : **Compare & pull request** → **Create pull request**.

---

## Tâche 3 : API : route `/classes`

**But.** L'API (`main.py`) sait analyser une photo, mais ne dit pas **quelles plantes elle connaît**.
Vous ajoutez l'adresse `GET /classes` qui renvoie la liste des 38 classes.

### Préparer (une seule fois)

```bash
git config --global user.name "Prénom Nom"
git config --global user.email "votre-email-github@exemple.com"   # l'e-mail de VOTRE compte GitHub
git clone https://github.com/Melizara/plant_detector.git
cd plant_detector
git checkout -b route-classes
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pytest                                   # doit afficher : 15 passed
```

> **Sous Windows**, la bibliothèque du modèle ne s'installe pas : utilisez **WSL** (`wsl --install` dans
> PowerShell, puis toutes les commandes dans le terminal Ubuntu).

### Étape A : la route

Dans `main.py`, **juste avant la dernière ligne** (`app = gr.mount_gradio_app(...)`), ajoutez et
**complétez la ligne À COMPLÉTER** :

```python
class ClassInfo(BaseModel):
    index: int
    label: str
    plante: str
    categorie: str
    saine: bool
    maladie: str | None


@app.get("/classes", response_model=list[ClassInfo], tags=["diagnostic"])
def classes(plante: str | None = Query(None, description="Filtrer par plante, ex. : Tomate")) -> list[ClassInfo]:
    resultat = []
    for index, label in enumerate(get_classifier().labels):
        d = diagnose(label)
        # À COMPLÉTER : si `plante` est donné et différent de d.plante (sans tenir compte des
        # majuscules : comparez les deux en .lower()), passer à la suite avec `continue`
        resultat.append(
            ClassInfo(index=index, label=label, plante=d.plante, categorie=d.categorie, saine=d.saine, maladie=d.maladie)
        )
    return resultat
```

Ajoutez aussi `GET  /classes` dans la liste des routes, en haut du fichier (docstring).

**Vérifier :** `uvicorn main:app --port 7860`, puis ouvrez http://localhost:7860/docs → `GET /classes` →
**Try it out** → **Execute**. Essayez avec et sans `plante = tomate`.

→ Commit : `git add main.py && git commit -m "Ajoute la route GET /classes"`

### Étape B : les tests

Dans `tests/test_api.py`, ajoutez ce test, puis **écrivez vous-même les 2 suivants** :

```python
def test_classes_liste_les_38_classes(client):
    r = client.get("/classes")
    assert r.status_code == 200
    assert len(r.json()) == 38
    assert r.json()[0]["label"] == "apple apple scab"
```

- `test_classes_filtre_par_plante` : `/classes?plante=tomate` renvoie **10** classes, toutes avec
  `plante == "Tomate"`.
- `test_classes_plante_inconnue` : `/classes?plante=banane` renvoie une liste **vide**.

**Vérifier :** `pytest` affiche **18 passed**.

→ Commit et envoi :
```bash
git add tests/test_api.py && git commit -m "Teste la route GET /classes"
git push origin route-classes
```
Sur GitHub : **Compare & pull request** → **Create pull request**.

---

## Melizara : relecture et mise en ligne

1. Pour chaque pull request : la récupérer (`git fetch origin && git checkout <branche>`), lancer `pytest`,
   demander des corrections si besoin, puis **Merge pull request** sur GitHub.
2. Après les tâches 1 et 2 : `bash scripts/deploy_space.sh` (régénère `plant_data.json` avec les nouvelles
   fiches et met le site à jour). Il faut l'outil `hf` : `pip install -U huggingface_hub` dans le `.venv`
   du projet (le jeton Hugging Face est déjà enregistré sur la machine).
3. Ajouter au `README.md` une section **« Équipe et rôles »** : qui a fait quoi, avec le lien de chaque
   pull request.
