# La ville : carte 3D façon jeu en monde ouvert

Projet à part, sans lien avec le code du jeu. Tout est dans `map/`.

## Contenu
- **Monde** (2,3 × 1,8 km) : centre-ville, rues new-yorkaises, Les Briques et Quai Rouille (quartiers populaires, 286 logements ouverts, 8 modèles de logement répétés), Les Érables (12 maisons différentes), port, aéroport, centre commercial, fête foraine, circuit, stade, montagnes, lac, plage, mer.
- **7 quartiers ajoutés** (`scripts/zones/quartiers.py q6` à `q12`) : La Finance (tours, ascenseurs jusqu'au 32e niveau), Petit Tokyo, Vieille Ville et cathédrale, zone industrielle, Gare Centrale et parc Lincoln, caserne et pénitencier, campagne des Tilleuls.
- **Rendu** (`web/rendu.js`) : ciels photo jour, soir et nuit (`web/ciels.py`), ombres, occlusion, halo lumineux, fenêtres et néons éclairés la nuit, herbe 3D, vitraux, sols et façades vieillis. Matières photo partagées entre toutes les zones (`scripts/matieres.py`, `scripts/textures3.py`).
- **Objets scannés** (`scripts/modeles2.py`, `scripts/decals.py`, `web/props.py`, `web/props.mjs`) : 746 objets (meubles, rue, industrie, plantes, usure, graffitis), version fine de près et légère de loin, chargés seulement à l'approche.
- **Pièces habillées** (`scripts/objets4.py`) : meubles scannés, livres, vaisselle, éclairage calculé au plafonnier.
- **Ville habillée** (`scripts/zones/habillage.py`) : environ 26 000 objets posés d'après les sols et les murs exportés. À relancer après toute modification d'une zone.
- **Immeubles complets** (`scripts/zones/pieces.py`, `blocs.py`) : 90 bâtiments, 19 modèles, 47 types de pièces, 3 207 pièces meublées ; chaque étage est accessible par l'escalier ou l'ascenseur (hôpital, lycée, hôtel de ville, hôtel de police, Grand Hôtel, tours de bureaux, manoirs, immeubles d'habitation, boutiques). Les pièces sont des modèles répétés.
- **101 véhicules** (`web/catalogue_vehicules.json`, `web/voitures.mjs`) : version proche et version lointaine, roues et portière conducteur séparées, position du siège. Les véhicules militaires et d'aéroport ont une cabine fermée ; les aéronefs sont décoratifs.
- **81 personnages** (`web/catalogue_habitants.json`, `web/habitants.mjs`) : même squelette et même dépliage de la tête, d'où le mélange de deux parents calculé dans `jeu.js` (`Perso.melange`).
- **60 coupes, 29 teintes** (`scripts/humain/coupes.py`), générées sur la tête de chaque personnage.
- **Animations** (`scripts/humain/anim_rb.py`) : capture de mouvement (repos, marche, course, sprint, danse, téléphone…) et entrée en voiture, conduite, éjection calculées.
- **Collisions** : `web/data/<zone>_col.glb`.
- **Version navigateur** : `web/` (three.js). Servir le dossier `web/` avec un petit serveur local après `python3 web/lots.py`.

## Reconstruire
```
cd scripts
python3 city.py                         # centre-ville
python3 zones/monde.py; python3 zones/blocs.py; python3 zones/villas.py
python3 zones/pauvres.py briques; python3 zones/pauvres.py quai
python3 zones/lieux.py aero             # port, mall, fete, circuit, stade
python3 zones/quartiers.py q6             # q6 à q12, après blocs.py
python3 matieres.py                     # matières partagées
python3 zones/habillage.py                 # en dernier, après l'export de toutes les zones
cd ../web; python3 props.py; node props.mjs; python3 exporte.py zone ../export/monde.blend monde; bash pack.sh monde
node site.mjs <dossier>   # version en ligne (GitHub Pages, branche gh-pages)
```
Véhicules : `node web/voitures.mjs <glb vinish.dev> <sortie> web/catalogue_vehicules.json`. Personnages : `node web/habitants.mjs <glb Rocketbox> <glb Rocketbox 2> web/data`, puis `scripts/humain/anim_rb.py`. Les anciens véhicules et personnages (`modeles/`, `export/vehicules.glb`, `export/personnages/`) ne sont plus utilisés par la version navigateur.

Les scripts attendent `bpy`, `numpy`, `scipy`, `pillow`, et `@gltf-transform` pour la compression. `humain/donnees.py` attend une copie de MakeHuman.

## Sources
- Véhicules : 3D models by vinish.dev (https://vinish.dev/free-3d-models/), CC BY 4.0, allégés et découpés. **Garder ce crédit dans tout jeu qui les utilise.**
- Personnages et capture de mouvement : Microsoft Rocketbox, licence MIT.
- Textures et objets : Poly Haven (CC0). Usure, égouts, coulures, graffitis : ambientCG (CC0). Coupes : MakeHuman (CC0).
- Arbres, palmiers et mobilier de rue (Sketchfab via Objaverse, **CC BY 4.0, crédit obligatoire**, liens dans `modeles/credits.json`) : evolveduk (Coconut Palm, Beech tree, Curly Palm, Maple Tree, Date Palm) ; Lukas Petr (Yellow Rusted Hydrant) ; Mattyew (Goldfinger Parking Meter (Q's Lab)) ; YJ_ (dumpster) ; Raphael Escamilla (Green City Trash Can) ; bpcrews (Modern Street Props) ; Fayruso (American fire hydrant) ; louis-muir (American Traffic Light) ; aliyeredon (Realistic Tree Vol.1, Realistic Tree Vol.2) ; thethieme (Dumpster (Old and weathered)) ; Caboose3d (Newspaper Dispenser).
- Marques et noms : inventés.

## Circulation et passants
- `web/reseau.py` calcule le réseau routier (carrefours, voies, trottoirs) à partir de `scripts/zones/plan.py` et l'écrit dans `web/data/reseau.json`. À relancer après un nouvel export de `q1` ou un changement de routes (il retire aussi les anciens feux fixes du centre).
- `web/trafic.js` fait rouler les voitures : 42 véhicules avec conducteur sur ordinateur, 9 sur téléphone, recyclés autour du joueur. Feux tricolores animés, distances de sécurité, priorités aux carrefours, clignotants, feux stop, phares la nuit.
- Passants : 30 sur ordinateur, 8 sur téléphone (marche, course, téléphone, discussions à deux), dans `web/jeu.js`.

## Tous les étages
- `scripts/zones/plateau.py` remplit une enveloppe existante : pièces meublées, couloirs, escalier, ascenseur, dalles (`plateau`), ou une mezzanine (`mezz` dans `quartiers.py`).
- Zones ajoutées : `q13` (étages du centre-ville, 45 étages), `q14` (étage du terminal), `q15` (mezzanines du port et cabines du cargo). Commande : `python3 zones/quartiers.py q13`, puis export habituel. Elles utilisent les pièces de `q5`.
- Tours Hélice (34 étages) et Panorama (23 étages) ouvertes dans `q6` ; bureaux en mezzanine dans les entrepôts de `q9` ; tour de contrôle et miradors accessibles.
- Restent des volumes d'un seul tenant, sans étage à remplir : hangars, gare, cathédrale, halle, grange, tribunes, silos.
- Après un export de `q1`, relancer `web/reseau.py`.

## Rendu réaliste
- `web/lumiere.py` calcule par lancer de rayons un volume de lumière (`web/data/lumiere.bin`, une mesure tous les 2 m sur 8 hauteurs) : ciel visible, rebond du soleil, lampes. `web/rendu.js` s'en sert pour assombrir ruelles et porches, éclairer les pièces et masquer les reflets. À relancer en dernier, après tous les exports.
- `web/traces.py` dessine l'usure des chaussées (`web/data/routes.webp`) : voies polies par les pneus, huile, reprises de bitume.
- `scripts/textures5.py` refait bitume, trottoirs, briques, enduits et béton à partir de photos ; `scripts/feuilles5.py <dossier des rameaux d'origine>` densifie le feuillage.
- `scripts/arbres.py` et `scripts/modeles5.py` préparent les arbres et le mobilier de rue (`modeles/arbres_jeu.npz`, `modeles/objets5.blend`).
- Carrosseries : vernis avec reflets du ciel, des façades et de la chaussée (`laque` dans `web/rendu.js`).

## Version en ligne et téléphone
- En ligne : https://owenmtp1.github.io/EveryoneHasSecret/ (branche `gh-pages`, un seul commit remplacé à chaque mise à jour).
- `node web/site.mjs <dossier>` lit `web/data` et écrit le site : un fichier par objet, véhicule, habitant ou pièce ; variantes téléphone dans `data/m` ; collisions en dalles de 32 ou 64 m avec arbre de recherche déjà calculé (`k_*`) ; silhouettes de la ville lointaine (`loin.bin`). Il attend `@gltf-transform`, `meshoptimizer`, `sharp` dans `/tmp/gt` et `three@0.170`, `three-mesh-bvh@0.8.3` dans `/tmp/gt3`.
- `web/jeu.js` charge les quartiers à l'approche et les retire de la mémoire en s'éloignant (`majZones`, `majDalles`, `majImm`). La page n'est plus prévue pour tourner directement sur `web/data` : passer par `site.mjs`.
- Résolution, ombres et distances baissent toutes seules si l'appareil peine (`adapte`).

## Physique et conduite
- `web/physique.js` : murs solides même à grande vitesse (avance par pas de 32 cm), dérapages, chocs entre véhicules, tôle froissée, passants renversés qui se relèvent. Les objets de rue (lampadaires, poubelles, bancs, bornes, distributeurs de journaux, bennes) se renversent selon leur masse, calculée par `cassable` dans `web/site.mjs`, et reviennent quand on s'est éloigné de 150 m. Les petites plantes n'ont plus de collision.
- `scripts/modeles6.py` prépare les meubles réalistes (`modeles/objets6.blend`), `scripts/objets6.py` les pose à la place des formes simples, `scripts/bois6.py` refait le bois. Auteurs dans `modeles/credits.json` (CC BY 4.0).

## Armes, interface et modes de jeu

- `scripts/choix_armes.py`, `scripts/modeles7.py`, `scripts/icones7.py` : préparation des 69 armes et explosifs et des 32 équipements (sens, prise, taille) puis des icônes. Le fichier `modeles/objets7.blend` (300 Mo) n'est pas versionné, il se régénère avec `modeles7.py <dossier des glb> .`
- `web/armes.js` : catalogue (dégâts, cadence, portée, prix), sons de synthèse, particules, poses des bras, tirs, coups, grenades, charges, mines, feu, dégâts aux véhicules, adversaires et alliés.
- `web/modes.js` : interface, sac, roue des armes, paramètres, boutiques, banque, garage, police, 9 métiers, itinéraire, construction, 20 territoires et 6 bandes. La partie est enregistrée dans le navigateur (`localStorage.partie`).
- Tout est jouable seul : il n'y a pas encore de serveur multijoueur.
