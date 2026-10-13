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
| `Start-WGTerminal Blue -Wide` | la même fenêtre en caractères plus grands et plus larges |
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
- `-Wide` variante de confort, hors proportions du film : cellule de 16×30 pixels au lieu de 8×20,
  donc des caractères une fois et demie plus hauts et deux fois plus larges. Se combine avec
  `-Font`. Tailles qui tombent pile : **30 et 60** (par défaut 30, ou 60 à partir de 150 %).
- `-Palette Mono` (défaut) les 16 couleurs de la console deviennent des niveaux de luminosité du
  phosphore ; `Tinted` leur laisse une pointe de teinte (erreurs rougeâtres, etc.).

Lancement rapide : raccourci « WOPR - Bleu (film) » sur le bureau ; les douze raccourcis (six
thèmes, chacun en version film et en version « - large ») sont dans `shell:programs\WGTerminal`
(Windows + R). Le menu Démarrer peut ne les afficher qu'après une fermeture de session.

Pour l'avoir à chaque ouverture de PowerShell, ajouter `Set-WGTheme Blue` à `$PROFILE`.
Pour Windows Terminal (absent de Windows 10 LTSC 2019) : `powershell/windows-terminal-schemes.json`,
non testé ici.

## La police

Six fichiers dans `dist/fonts`, 437 glyphes chacun, construits par `font/build.py` à partir de
matrices 8×10 en texte (`font/src/*.txt`) :

| Fichier | Nom de famille | Rendu |
|---|---|---|
| `WGTerminal-Solid.ttf` | WGTerminal | points pleins |
| `WGTerminal-Scan.ttf` | WGTerminal Scan | lignes de balayage nettes |
| `WGTerminal-CRT.ttf` | WGTerminal CRT | lignes de balayage arrondies |
| `WGTerminal-WideSolid.ttf` | WGT Wide | points pleins, cellule large |
| `WGTerminal-WideScan.ttf` | WGT Wide Scan | lignes de balayage nettes, cellule large |
| `WGTerminal-WideCRT.ttf` | WGT Wide CRT | lignes de balayage arrondies, cellule large |

Les trois « Wide » reprennent exactement les mêmes matrices de points ; seule la cellule change :
1:1,875 au lieu de 1:2,5 (chaque point fait 2×3 pixels à la taille 30), et chaque rangée de points
est allumée sur deux tiers de sa hauteur au lieu de la moitié. C'est une variante de lisibilité,
qui ne prétend pas aux proportions du film.

### Vérification de la police de référence

`tools/fit.py` cale une grille de points sur chacune des lignes de texte lisibles des 14 captures (une centaine)
(position, pas, pente, flou), puis `tools/compare.py` redessine la police sur cette grille sous
l'image du film. Résultat : `dist/verification.png` (film au-dessus, police en dessous).

- **Les glyphes de Michael Walden visibles dans les captures sont exacts au point près** : toutes
  les capitales sauf X, les chiffres, `a c d e g h i l m n o p s t v`, et `# ' ) * , - . : ? { }`.
  Les empattements du D, du B, du I et du T, le point du `?` qui descend sous la ligne de base :
  tout est dans le film. Réserve : les chiffres autres que 1 et 2 et les minuscules n'apparaissent
  qu'en petit (1,3 à 2 pixels d'image par point), l'accord y est visuel et statistique, pas point
  par point.
- Les autres glyphes ne peuvent pas être contrôlés avec ces captures (résolution ou absence à
  l'écran). Ils viennent désormais de la ROM de la carte vidéo, voir « La ROM d'origine ».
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

- Trois de ces écarts se tranchent avec les captures, en faveur de Walden : `3`, `?`, `Z`.
- Lord Nightmare déclare lui-même `$`, `"`, `@`, `_`, `+`, `` ` ``, `~`, `j` devinés.
- La ROM (ci-dessous) départage le reste : Walden avait raison pour `3 > ? Z ^` et `` ` `` ; pour
  les douze autres (`" $ % ( + < @ _ j w | ~`), son dessin n'est pas celui de la ROM.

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
6 points sur 7. Les deux polices internes du CRT 8002 reproduites dans le manuel (7×11 et 5×7) ne
sont pas celle du film.

### La ROM d'origine

**La police du film est celle de l'EPROM « 6×7 » de la carte Solid State Music VB3.** Herb Johnson
([retrotechnology.com, page SSM](https://www.retrotechnology.com/herbs_stuff/s_ssm.html)) a
retrouvé et numérisé le dump imprimé de cette EPROM (« ROM CONTENTS », 2048 octets, SSM 1981).
Son scan (8 Mo) n'est pas dans le dépôt : il se télécharge sur
https://www.retrotechnology.com/z/SSM_VB3_6by7ROM.JPG, à placer dans `references/SSM VB3/`. Le
même dump figure page 97 du
[manuel de la VB3](https://deramp.com/downloads/mfe_archive/010-S100%20Computers%20and%20Boards/01-Solid%20State%20Music/10-SSM%20S100%20Boards/SSM%20VB3%20Video/SSM-VB3.pdf).

- `tools/rom_ocr.py` relit la page : 128 lignes de 16 octets, un caractère par ligne, un octet par
  ligne de balayage, bit 6 à gauche. Contrôle intégré : les 384 chiffres de la colonne d'adresses,
  connus d'avance, sont tous relus juste. Résultat dans `ssm_vb3_6x7.hex` et `ssm_vb3_6x7.bin`.
- `tools/rom_compare.py` compare aux matrices de la police. **80 glyphes sur 95 étaient identiques
  au point près à la transcription de Walden**, dont tous ceux contrôlés sur le film sauf `(` : une
  telle coïncidence est exclue, la carte est identifiée.
- Les 15 autres suivent maintenant la ROM : `! " $ % ( + < @ _ j q w x | ~`. Ce sont les glyphes
  que Walden avait devinés ou mal vus ; les trois retouches de la version 1.0 (`+`, `_`, `~`)
  étaient fausses elles aussi. La barre `|` est pleine sur les dix lignes, le `_` est sur la ligne
  de base, le `!` a un point de deux lignes de haut.
- Cas du `(` : la ROM le place une colonne plus à gauche que Walden, symétrique du `)` comme `<`
  l'est de `>`. Il n'apparaît dans les captures que dans les numéros de téléphone de 0:26, à
  1,4 pixel d'image par point : les onze lignes de gauche, au bord de l'image, penchent pour
  Walden, les onze de droite pour la ROM. Les captures ne tranchent pas, la ROM est suivie.
- Les codes 00 à 1F de la ROM sont des pictogrammes de deux lettres (NU, SH, SX…) ; ce sont eux que
  la production a remplacés par des segments de droite. Ils ne sont pas dans la police.
- L'octet 7F5 est imprimé `0A` là où le damier du caractère 7F ferait attendre `2A` : coquille de
  la page ou contenu réel, à vérifier sur une puce.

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
python -I tools/rom_ocr.py "references/SSM VB3/SSM_VB3_6by7ROM.JPG" "references/SSM VB3/ssm_vb3_6x7"
python tools/rom_compare.py "references/SSM VB3/ssm_vb3_6x7.hex"      # ROM contre police
```

## État du projet et suite

Au 13 octobre 2026 : police et skin terminés, installés et testés (Windows PowerShell 5.1 et
PowerShell 7, console Windows 10 build 17763, écran à 125 %). Version 1.1 : les 95 caractères ASCII
sont ceux de l'EPROM de la SSM VB3, reçue de Herb Johnson le 13 octobre 2026 ; variante `-Wide`.

Points ouverts, mineurs :

- la position du `(` dans le film (voir « La ROM d'origine ») : une capture HD (Blu-ray) de la scène
  des numéros de téléphone, ajoutée dans `references/` et dans `tools/lines.py`, la confirmerait ;
- l'octet 7F5 de la ROM ;
- le `¡` (hors film) est encore le retournement de l'ancien `!`, pas de celui de la ROM.

## Organisation du dépôt

| Dossier | Contenu |
|---|---|
| `references/` | captures du film et police de Walden (fournies) ; `SSM VB3/` : lecture du dump de l'EPROM (`.hex`, `.bin`) ; le scan est à télécharger |
| `font/src/*.txt` | les glyphes, en matrices 8×10 lisibles et modifiables à la main |
| `font/build.py`, `font/generated.py` | construction des six TTF ; accents, cadres et blocs générés par règle |
| `dist/` | polices construites, spécimen, planche de vérification |
| `powershell/WGTerminal/` | le module (thèmes, police, fenêtre séparée) |
| `tools/` | mesure sur les captures (`fit.py`, `compare.py`), lecture de la ROM (`rom_ocr.py`, `rom_compare.py`), relecture d'un TTF (`extract_ttf.py`), tests console (`contest.ps1`, `shot.ps1`) |
| `Install.ps1`, `Uninstall.ps1` | installation par utilisateur, sans droits administrateur |

## Limites connues

- Console Windows 10 (build 17763) : le curseur bloc reste blanc-gris, sa couleur n'est pas réglable.
- Les noms de famille font moins de 16 caractères : au-delà, cette console retombe en silence sur
  une autre police.
- À une taille qui n'est pas multiple de 20 px réels (30 px avec `-Wide`), les lignes de balayage
  sont irrégulières.

## Licence

Dérivé de *WarGames Terminal Fonts* de Michael Walden (2007–2025, https://mw.rat.bz/wgterm),
**CC BY-NC-SA 4.0** : même licence ici, usage non commercial, attribution conservée.

Le dump de l'EPROM de la SSM VB3 a été retrouvé et numérisé par Herb Johnson, qui conserve et
diffuse la documentation Solid State Music : https://www.retrotechnology.com/herbs_stuff/s_ssm.html
