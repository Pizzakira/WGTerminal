# WGTerminal

Le terminal du film *WarGames* (1983) pour la console Windows : une police TrueType mesurée sur
les images du film, et un habillage PowerShell (couleurs phosphore, curseur bloc) qui s'ouvre dans
une fenêtre à part.

![specimen](dist/specimen.png)

## Installation

```powershell
powershell -ExecutionPolicy Bypass -File .\Install.ps1            # ajouter -Desktop pour des raccourcis sur le bureau
```

Sans droits administrateur : polices dans `%LOCALAPPDATA%\Microsoft\Windows\Fonts`, module dans
`Documents\PowerShell\Modules` et `Documents\WindowsPowerShell\Modules`, raccourcis dans
*Menu Démarrer > WGTerminal*. `Uninstall.ps1` retire le tout.

## Utilisation

| Commande | Effet |
|---|---|
| `Start-WGTerminal Blue` | ouvre une **nouvelle** fenêtre PowerShell habillée ; la console habituelle n'est pas touchée |
| `Set-WGTheme Green -Font CRT -Size 40` | habille la console courante |
| `Reset-WGTheme` | la remet comme avant |
| `Get-WGTheme` | liste les thèmes |

Thèmes — les quatre premiers sont mesurés sur les captures (pixels les plus lumineux du phosphore,
médiane du fond) :

| Thème | Texte | Fond | Source |
|---|---|---|---|
| `Blue` | `#8AD2FF` | `#262324` | écran de David Lightman, 0:21 |
| `Joshua` | `#A8F1FE` | `#12152D` | dialogue avec Joshua, 0:39–0:41 |
| `Green` | `#6EEB9A` | `#020503` | console de tir du silo, 0:04 |
| `Norad` | `#A0E8CE` | `#020204` | NORAD, « CHANGES LOCKED OUT », 1:44 |
| `Amber` | `#FFB000` | `#140C00` | hors film |
| `White` | `#E6EEFF` | `#0C0D10` | hors film |

Options communes à `Set-WGTheme` et `Start-WGTerminal` :

- `-Font Scan` (défaut) une ligne de balayage par rangée de points, comme sur le tube du film ;
  `Solid` points pleins, plus lisible ; `CRT` lignes de balayage arrondies, pour les grandes tailles.
- `-Size` hauteur de cellule en pixels réels. **20 et 40 tombent pile sur la grille** (cellule 8×20
  ou 16×40). Par défaut 20, ou 40 à partir de 150 % de mise à l'échelle. La mise à l'échelle de
  l'écran est compensée ; si la fenêtre change d'écran, relancer `Set-WGTheme`.
- `-Palette Mono` (défaut) les 16 couleurs de la console deviennent des niveaux de luminosité du
  phosphore ; `Tinted` leur laisse une pointe de teinte (erreurs rougeâtres, etc.).

Lancement rapide : raccourci « WOPR - Bleu (film) » sur le bureau ; les six raccourcis sont dans
`shell:programs\WGTerminal` (Windows + R). Le menu Démarrer peut ne les afficher qu'après une
fermeture de session.

Pour l'avoir à chaque ouverture de PowerShell, ajouter `Set-WGTheme Blue` à `$PROFILE`.
Pour Windows Terminal (absent de Windows 10 LTSC 2019) : `powershell/windows-terminal-schemes.json`,
non testé ici.

## La police

Trois fichiers dans `dist/fonts`, 437 glyphes chacun, construits par `font/build.py` à partir de
matrices 8×10 en texte (`font/src/*.txt`) :

| Fichier | Nom de famille | Rendu |
|---|---|---|
| `WGTerminal-Solid.ttf` | WGTerminal | points pleins |
| `WGTerminal-Scan.ttf` | WGTerminal Scan | lignes de balayage nettes |
| `WGTerminal-CRT.ttf` | WGTerminal CRT | lignes de balayage arrondies |

### Vérification de la police de référence

`tools/fit.py` cale une grille de points sur chacune des lignes de texte lisibles des 14 captures (une centaine)
(position, pas, pente, flou), puis `tools/compare.py` redessine la police sur cette grille sous
l'image du film. Résultat : `dist/verification.png` (film au-dessus, police en dessous).

- **Les glyphes de Michael Walden visibles dans les captures sont exacts au point près** : toutes
  les capitales sauf X, les chiffres, `a c d e g h i l m n o p s t v`, et `# ' ( ) * , - . : ? { }`.
  Aucune correction à faire sur ceux-là. Les empattements du D, du B, du I et du T, le point du `?`
  qui descend sous la ligne de base : tout est dans le film. Réserve : les chiffres autres que 1 et 2
  et les minuscules n'apparaissent qu'en petit (1,3 à 2 pixels d'image par point), l'accord y est
  visuel et statistique, pas point par point.
- Les autres glyphes ne peuvent pas être contrôlés avec ces captures (résolution ou absence à
  l'écran). Ils sont repris tels quels, sauf trois des 14 que Walden dit avoir inventés, retouchés
  pour la cohérence : `+` ramené à 5 points de large comme `-` et `=`, `_` descendu sous la ligne
  de base et élargi, `~` centré à mi-hauteur.
- **Proportions** : la cellule mesurée fait de 1:2,0 à 1:2,5 selon l'angle de prise de vue, 1:2,4–2,5
  sur les plans de face. La police adopte 1:2,5, soit 8×20 pixels : c'est la proportion d'un affichage 80×24 sur un tube 4:3,
  format confirmé par l'article de 1984 cité plus bas.
  La version « Normal » de Walden (8×10) est donc deux fois trop écrasée, ses versions « Double » et
  « Raster » ont la bonne proportion.
- **Balayage** : dans le film, chaque rangée de points est une seule ligne de balayage, les points
  voisins d'une même rangée se fondent en un trait continu, et le soulignement est une ligne pleine
  sur la dixième rangée de la cellule. C'est ce que dessinent `Scan` et `CRT`.

### Recoupement avec les autres projets

| Projet | Méthode | Ce qu'on en tire |
|---|---|---|
| [WarGames Terminal Fonts](https://mw.rat.bz/wgterm/), M. Walden | transcription manuelle des images du film, 2007 | base de cette police |
| [WOPR Tweaked](https://fontstruct.com/fontstructions/show/1854233/wopr-terminal-1), Lord Nightmare (CC BY-SA 3.0) | redessin indépendant d'après captures, FontStruct, 2020 | seconde transcription, comparée point par point |
| [sirjamesp/WarGamesFont](https://github.com/sirjamesp/WarGamesFont) | aucune : c'est « Glass TTY VT220 » renommée | rien, ce n'est pas la police du film |
| [zompiexx/wargames](https://github.com/zompiexx/wargames), [alainfurter/woprcrt-terminal](https://github.com/alainfurter/woprcrt-terminal), [ldodds/scifi-terminals](https://github.com/ldodds/scifi-terminals) | simulateurs des dialogues ; polices empruntées (Walden, WOPR Tweaked, VT323) | pas de travail sur les glyphes |

`tools/extract_ttf.py` relit une police TrueType à matrice de points en matrices 8×10. Appliqué à
*WOPR Tweaked* (copie trouvée dans le dépôt woprcrt-terminal, version antérieure à sa révision de
novembre 2025) : **76 glyphes sur 94 identiques à Walden, 18 différents** (`" $ % ( + 3 < > ? @ Z ^ _ `` ` `` j w | ~`).

- Quatre de ces écarts se tranchent avec les captures, tous en faveur de Walden : `(`, `3`, `?`, `Z`.
- Lord Nightmare déclare lui-même `$`, `"`, `@`, `_`, `+`, `` ` ``, `~`, `j` devinés ; il a depuis
  aligné son `$` sur celui de Walden.
- Restent `%`, `<`, `>`, `^`, `w`, `|`, que les deux disent avoir vus et dessinent différemment
  (décalage d'une colonne, barre verticale pleine ou brisée). Rien ici ne permet de trancher : la
  version de Walden est conservée.
- Mes trois retouches (`+` sur 5 points, `_` sous la ligne de base, `~` à mi-hauteur) rejoignent les
  choix de Lord Nightmare.

### Origine matérielle

L'article de CompuPro [« Making WarGames »](http://bitsavers.org/magazines/Mini-Micro_Systems/198406_Making_Wargames.pdf)
(Mini-Micro Systems, juin 1984) établit que l'affichage est en **80 colonnes × 24 lignes**, balayé à
24 images/s pour la caméra, et que la police est celle de la ROM d'origine d'une carte vidéo S-100,
dont 34 caractères de contrôle ont été remplacés par des segments de droite pour dessiner les cartes.
Lord Nightmare la croyait dessinée pour le film ; l'article dit le contraire.

L'article ne nomme pas la carte et les témoignages divergent (STB ou Solid State Music). Le
[manuel de la SSM VB3A](http://www.s100computers.com/Hardware%20Folder/SSM/VB3/VB3.htm) décrit un jeu
de caractères alternatif « 6×7 » en EPROM, recommandé à 8 points par caractère et 10 lignes de
balayage par rangée : c'est exactement la cellule 8×10 mesurée sur le film, avec des capitales de
6 points sur 7. **C'est une concordance, pas une preuve.** Le dump de cette EPROM n'est pas en ligne
(retrotechnology.com le fournit sur demande) ; il permettrait de vérifier les 95 glyphes, y compris
ceux que personne n'a vus à l'écran. Les deux polices internes du CRT 8002 reproduites dans le manuel
(7×11 et 5×7) ne sont pas celle du film.

### Ce qui a été ajouté

- Métriques : em = hauteur de cellule, donc net à 20 px et 40 px (les TTF de référence ne sont nets
  qu'à 14, 43 et 57).
- Lettres accentuées et signes de Windows-1252, tracé de cadres (simple et double), blocs et trames,
  flèches, grec et maths des pages de code 437/850. Aucun n'existe dans le film : ils sont dessinés
  dans le même style, sur la même matrice.
- Rendu noir et blanc sans franges ClearType pour `Solid` et `Scan`.

### Reconstruire

```
pip install fonttools pillow numpy scipy
python font/build.py                      # -> dist/fonts
python tools/fit.py                       # ~10 min, -> tools/fits.pkl
python tools/compare.py out.png 15 src    # film contre police
```

## État du projet et suite

Au 12 octobre 2026 : police et skin terminés, installés et testés (Windows PowerShell 5.1 et
PowerShell 7, console Windows 10 build 17763, écran à 125 %).

Point ouvert : six caractères (`% < > ^ w |`) sur lesquels les deux transcriptions connues divergent,
et une quinzaine jamais vus à l'écran. Une demande a été envoyée le 12 octobre 2026 à
retrotechnology.com (hjohnson@retrotechnology.com) pour obtenir « SSM VB3 6 X 7 character EPROM retrofit - ROM dump, 6 pgs ».

À réception :

1. déposer le document dans `references/` ;
2. transcrire le dump en matrices 8×10 et le comparer à `font/src/10-ascii.txt` ;
3. s'il correspond aux glyphes déjà vérifiés sur le film, la carte est identifiée : corriger alors
   les caractères divergents ou inventés d'après la ROM, relancer `python font/build.py` puis
   `Install.ps1` ;
4. s'il ne correspond pas, la piste SSM est écartée ; reste la carte STB citée par un témoin.

Autre moyen de trancher : des captures HD (Blu-ray) des scènes où ces caractères apparaissent, à
ajouter dans `references/` et dans `tools/lines.py`.

## Organisation du dépôt

| Dossier | Contenu |
|---|---|
| `references/` | captures du film et police de Walden (fournies) |
| `font/src/*.txt` | les glyphes, en matrices 8×10 lisibles et modifiables à la main |
| `font/build.py`, `font/generated.py` | construction des trois TTF ; accents, cadres et blocs générés par règle |
| `dist/` | polices construites, spécimen, planche de vérification |
| `powershell/WGTerminal/` | le module (thèmes, police, fenêtre séparée) |
| `tools/` | mesure sur les captures (`fit.py`, `compare.py`), relecture d'un TTF (`extract_ttf.py`), tests console (`contest.ps1`, `shot.ps1`) |
| `Install.ps1`, `Uninstall.ps1` | installation par utilisateur, sans droits administrateur |

## Limites connues

- Console Windows 10 (build 17763) : le curseur bloc reste blanc-gris, sa couleur n'est pas réglable.
- Les noms de famille font moins de 16 caractères : au-delà, cette console retombe en silence sur
  une autre police.
- À une taille qui n'est pas multiple de 20 px réels, les lignes de balayage sont irrégulières.

## Licence

Dérivé de *WarGames Terminal Fonts* de Michael Walden (2007–2025, https://mw.rat.bz/wgterm),
**CC BY-NC-SA 4.0** : même licence ici, usage non commercial, attribution conservée.
