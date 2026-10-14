> Règles communes de la machine : E:\AGENTS\AGENTS.md (à lire d'abord).

# WGTerminal — fichier d'entrée et de reprise

**Dernière mise à jour :** 14/10/2026

Le terminal du film *WarGames* (1983) pour la console Windows : trois polices tirées de la ROM de caractères
de la carte vidéo SSM VB3 (Faithful, Movie, Comfort) et un module PowerShell qui habille une fenêtre
(couleurs de phosphore mesurées sur le film, curseur bloc). WOPR, le nom des fenêtres, est l'ordinateur du
NORAD dans le film (*War Operation Plan Response*). Le détail technique est dans `README.md` (en anglais).

## Dépôt

- GitHub privé `Pizzakira/WGTerminal`, branche `main`, cloné ici le 14/10/2026 (fait sur un autre PC,
  sous Windows 10, avant cette date).
- Identité git fixée **pour ce dépôt seulement** : `Pizzakira <Pizzakira@users.noreply.github.com>`
  (aucune identité globale sur ce PC).
- `Versions\` (sauvegardes avant modification) est exclu de git par `.gitignore`.

## État au 14/10/2026

- Installé sur ce PC (`Install.ps1`, par utilisateur, sans droits administrateur) : polices dans
  `%LOCALAPPDATA%\Microsoft\Windows\Fonts`, module dans `Documents\PowerShell\Modules` et
  `Documents\WindowsPowerShell\Modules`, six raccourcis dans *Menu Démarrer > WGTerminal*, raccourci
  **WOPR** sur le bureau (Bleu, Comfort). Vérifié par capture d'écran.
- Commits du jour, poussés :
  - `ecdaa46` : `Start-WGTerminal` ouvre la fenêtre par `conhost.exe` (correctif Windows 11).
  - `1b3ad89` : `Install.ps1` pose toujours le raccourci WOPR (Bleu, police de `-Font`) sur le bureau ;
    `Uninstall.ps1` le retire.
- Après toute modification du module : relancer `Install.ps1`, qui recopie le module installé.

## Pièges

- **Windows 11 + Windows Terminal** : une nouvelle console est confiée à Windows Terminal, qui ignore le
  profil `HKCU\Console\WOPR` et les réglages de police et de couleurs : la fenêtre devient un onglet sans
  habillage. Corrigé en lançant par `conhost.exe`. `Set-WGTheme` tapé dans un onglet Windows Terminal reste
  sans effet visible : ouvrir d'abord une console classique (`conhost.exe powershell`).
- `Install.ps1` met à jour les raccourcis de thème déjà présents sur le bureau : un raccourci retouché à la
  main y est réécrit.
- Le README annonce « testé sur Windows 10 build 17763 » : ce PC est sous Windows 11 build 26200.

## Prochain geste

Rien en attente. Pistes : tester `Uninstall.ps1` puis réinstaller ; essayer les schémas de couleurs
`powershell/windows-terminal-schemes.json` dans Windows Terminal (jamais testés).
