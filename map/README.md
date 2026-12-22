# Map – quartier 01

Ville en 3D pour un jeu à part. **Aucun lien avec le jeu EveryoneHasSecret** : rien hors de `map/` n'est modifié.

| Dossier | Contenu |
|---|---|
| `export/quartier_01.blend` | scène Blender (5.3), à ouvrir avec `textures/` à côté |
| `export/quartier_01.glb` | version moteur de jeu (glTF, compression Draco) |
| `textures/` | textures PBR générées par script, originales, CC0 |
| `scripts/` | code qui construit toute la scène |
| `apercus/` | images rendues avec Cycles |

## Lieux visitables (13)
- **Commissariat** : accueil, bureaux, bureau du chef, 3 cellules, interrogatoire, vestiaire, salle de pause, sortie parking
- **Supérette** : rayons, comptoir, frigos, réserve
- **Immeuble n° 12** : hall, escalier, appartement au 1er (salon-cuisine, salle de bain, chambre)
- **Café Mirador** (diner), **Bar Le Phare** (billard, bornes d'arcade), **Barbier**, **Tatoueur**, **Laverie**, **Garage Nitro**, **Banque Nova** et sa salle des coffres, **Boxe Club**, **Hôtel Aurora** (hall), **Disques**

Chaque lieu est une fonction de `scripts/lieux.py` ; les objets sont dans `props.py` et `props2.py`.
Les autres immeubles sont des façades avec un faux décor derrière les vitres.

## Reconstruire
```
pip install bpy==5.3.1 scipy pillow numpy      # Python 3.13
python3 scripts/textures.py
python3 scripts/textures2.py
python3 scripts/city.py --glb
npx @gltf-transform/cli resize --width 1024 --height 1024 export/quartier_01.glb export/quartier_01.glb
npx @gltf-transform/cli draco export/quartier_01.glb export/quartier_01.glb
python3 scripts/check_walk.py export/quartier_01.blend   # accès à pied à chaque lieu
python3 scripts/render.py export/quartier_01.blend apercus 1200 16
```
Les scripts utilisent la police DejaVu Sans Bold (`/usr/share/fonts/truetype/dejavu/`).

## Limites connues
- Pas encore de collisions simplifiées, de niveaux de détail (LOD) ni d'éclairage précalculé : à faire avant un vrai jeu fluide.
- Le `.glb` ne contient pas les lampes : à recréer dans le moteur.
- Portes ouvertes et fixes, pas d'animation.
