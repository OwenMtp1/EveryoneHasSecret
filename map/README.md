# La ville : carte 3D façon jeu en monde ouvert

Projet à part, sans lien avec le code du jeu. Tout est dans `map/`.

## Contenu
- **Monde** (2,3 × 1,8 km) : centre-ville, rues new-yorkaises, Les Briques et Quai Rouille (quartiers populaires, 286 logements ouverts, 8 modèles de logement répétés), Les Érables (12 maisons différentes), port, aéroport, centre commercial, fête foraine, circuit, stade, montagnes, lac, plage, mer.
- **75 véhicules** (`modeles/vehicules.blend`) : habitacle complet, porte conducteur séparée (charnière à l'origine de l'objet), roues séparées, position du siège dans les propriétés de l'objet.
- **30 personnages** (`modeles/personnages.blend`), squelette commun de 53 os ; `web/data/p_createur_*.glb` : visage mélangeable entre les parents du même sexe (shape keys).
- **60 coupes, 29 teintes** (`scripts/humain/coupes.py`), générées sur la tête de chaque personnage.
- **Animations** (`export/personnages/animations.json`) : repos, marche, course, conduite, monter, descendre, sortir le conducteur, moto.
- **Collisions** : `web/data/<zone>_col.glb`.
- **Version navigateur** : `web/` (three.js). Servir le dossier `web/` avec un petit serveur local après `python3 web/lots.py`.

## Reconstruire
```
cd scripts
python3 gamme.py --glb                  # véhicules
python3 humain/personnages.py --glb     # personnages et animations
python3 city.py                         # centre-ville
python3 zones/monde.py; python3 zones/blocs.py; python3 zones/villas.py
python3 zones/pauvres.py briques; python3 zones/pauvres.py quai
python3 zones/lieux.py aero             # port, mall, fete, circuit, stade
cd ../web; python3 exporte.py zone ../export/monde.blend monde; bash pack.sh monde
```
Les scripts attendent `bpy`, `numpy`, `scipy`, `pillow`, et `@gltf-transform` pour la compression. `humain/donnees.py` attend une copie de MakeHuman.

## Sources
Textures et objets : Poly Haven (CC0). Corps de base et squelette : MakeHuman (CC0). Marques, modèles et personnages : inventés.
