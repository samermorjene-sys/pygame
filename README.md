# Pamplona Duel Rush

Jeu 2D en Python/Pygame inspire de l'idee de "course en panique" de Power Pamplona,
transforme en duel competitif entre deux joueurs humains sur le meme clavier.

## Concept

- Mode **1v1 local** sur le meme clavier.
- Objectif : gagner des manches en atteignant la ligne d'arrivee ou en eliminant l'adversaire.
- Match en **best of 3** manches.
- Obstacles mobiles + objets tactiques (boost de vitesse, bouclier).

## Modifications apportees par rapport au jeu original

Par rapport a Power Pamplona (course solo avec un animal), ce projet introduit :

- une competition **deux joueurs simultanee** sur la meme piste ;
- un systeme de **manches** (best of 3) au lieu d'une partie unique ;
- des **objets tactiques** utilisables (boost, bouclier) ;
- une **ligne d'arrivee** en damier avec victoire si on la franchit ;
- une progression de difficulte via les niveaux (obstacles plus rapides) ;
- un fond de piste graphique avec bandes et marquages.

## Installation

```bash
python -m pip install -r requirements.txt
```

## Lancement

```bash
python main.py
```

## Commandes

| Joueur | Deplacement | Utiliser l'objet |
|--------|------------|-----------------|
| Joueur 1 | Z Q S D | E |
| Joueur 2 | Fleches directionnelles | Shift droit |

- **ENTREE** : demarrer depuis l'ecran d'accueil
- **P** : pause / reprendre
- **R** : rejouer (ecran game over)
- **Echap** : quitter (ecran game over)

## Exigences du cahier des charges couvertes

### Fonctionnalites obligatoires

- Ecran d'accueil avec titre et instruction de demarrage
- Ecran de jeu avec score, vies et niveau en temps reel
- Ecran de fin (game over) avec vainqueur et meilleur score
- Boucle de jeu a 60 FPS
- Gestion des evenements clavier
- Detection des collisions (joueurs/obstacles, joueurs/items, joueur/joueur)
- Score en temps reel + condition de victoire/defaite

### Fonctionnalites avancees implementees (4 sur 5)

1. **Niveaux de difficulte progressifs** : vitesse et frequence des obstacles augmentent
2. **Effets sonores** : pickup, hit, boost, bouclier, victoire de manche, game over (fallback silencieux si absent)
3. **Animations** : sprites avec deux frames (idle / course) alternant selon le deplacement
4. **High score** sauvegarde dans `highscore.txt`
5. **Ecran de pause** (touche P)

## Structure du projet

```
pamplona/
├── main.py              Point d'entree : python main.py
├── settings.py          Constantes globales (taille, vitesse, FPS...)
├── requirements.txt     Dependances Python
├── highscore.txt        Cree automatiquement lors de la premiere partie
├── README.md            Ce fichier
├── assets/
│   ├── images/          Sprites joueurs, obstacle, items, fond de piste
│   └── sounds/          Effets sonores WAV
└── src/
    ├── __init__.py
    ├── game.py          Classe Game : boucle principale et etats
    ├── player.py        Classe Player : mouvement, collision, animation
    ├── obstacle.py      Classe Obstacle : entite mobile hostile
    ├── item.py          Classe Item : objet ramassable
    ├── level.py         Classe LevelManager : difficulte et spawn
    ├── ui.py            Classe UI : rendu des ecrans et HUD
    ├── highscore.py     Classe HighScoreManager : lecture/ecriture fichier
    └── sound_manager.py Classe SoundManager : lecture des effets sonores
```

## Assets

- Images generees proceduralement via `pygame.draw` et sauvegardees en PNG.
- Sons generes proceduralement via `numpy` (syntese de formes d'onde).
- Aucune ressource externe protegee par le droit d'auteur.
