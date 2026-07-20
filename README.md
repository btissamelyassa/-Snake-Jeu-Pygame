# 🐍 Snake — Jeu Pygame (jouable en local et dans le navigateur)

Un jeu Snake complet réalisé avec **Pygame**, avec menu, sons, animations, score et sauvegarde du meilleur score. Le projet est compilé automatiquement en **WebAssembly** (via [pygbag](https://github.com/pygame-web/pygbag)) et déployé sur **GitHub Pages**, donc jouable directement depuis un navigateur, sans rien installer.

🎮 **[Jouer en ligne](https://<TON-USERNAME>.github.io/<NOM-DU-DEPOT>/)** *(remplace ce lien une fois le dépôt publié — voir section Déploiement ci-dessous)*

![Menu](screenshots/menu.png)
![Gameplay](screenshots/gameplay.png)

---

## ✨ Fonctionnalités

- 📋 **Menu principal** navigable au clavier (Jouer / Quitter)
- 🎬 **Animations** : yeux du serpent orientés selon la direction, nourriture qui pulse, titre du menu qui flotte
- 🎵 **Sons** générés directement en code (bip de collecte, son de game over) — aucun fichier audio externe requis
- 🏆 **Score en temps réel** + accélération progressive de la difficulté
- 💾 **Meilleur score sauvegardé** localement entre les parties (version desktop)
- 🌐 **Jouable dans le navigateur** grâce à la compilation WebAssembly (pygbag)

---

## 🕹️ Commandes

| Touche                  | Action                        |
|--------------------------|-------------------------------|
| Flèches / Z Q S D         | Déplacer le serpent           |
| Entrée                   | Valider (menu / rejouer)      |
| Échap                    | Revenir au menu / quitter     |

---

## 🚀 Lancer le jeu en local

Prérequis : Python 3.10+

```bash
git clone https://github.com/<TON-USERNAME>/<NOM-DU-DEPOT>.git
cd <NOM-DU-DEPOT>
pip install -r requirements.txt
python main.py
```

---

## 🌐 Démo web (WebAssembly)

Le jeu tourne aussi dans le navigateur grâce à [pygbag](https://github.com/pygame-web/pygbag), qui compile Pygame vers WebAssembly.

### Lien en ligne
Une fois le dépôt publié sur GitHub, la démo est automatiquement construite et déployée sur GitHub Pages à chaque `push` sur `main` (voir le workflow `.github/workflows/deploy.yml`).

### Construire la version web soi-même
```bash
pip install pygbag
python -m pygbag main.py
```
Cela ouvre un serveur local (`http://localhost:8000`) pour tester la version web, et génère les fichiers statiques dans `build/web/`.

---

## 📦 Publier ce projet sur GitHub et activer la démo en ligne

1. Crée un nouveau dépôt sur GitHub (ex. `snake-game`).
2. Pousse ce projet :
   ```bash
   git init
   git add .
   git commit -m "Initial commit - Snake game (Pygame)"
   git branch -M main
   git remote add origin https://github.com/<TON-USERNAME>/<NOM-DU-DEPOT>.git
   git push -u origin main
   ```
3. Va dans **Settings → Pages** du dépôt, et choisis **Source : GitHub Actions**.
4. Le workflow `deploy.yml` se déclenche automatiquement : il compile le jeu avec pygbag et le publie sur GitHub Pages.
5. Après quelques minutes, ton jeu est jouable à l'adresse :
   `https://<TON-USERNAME>.github.io/<NOM-DU-DEPOT>/`
6. Mets à jour le lien tout en haut de ce README avec cette URL.

---

## 🗂️ Structure du projet

```
snake-game/
├── main.py                      # Code du jeu (compatible desktop + web)
├── requirements.txt              # Dépendances Python
├── README.md
├── LICENSE
├── .gitignore
├── screenshots/                  # Captures d'écran pour le README / portfolio
│   ├── menu.png
│   └── gameplay.png
└── .github/workflows/deploy.yml  # CI/CD : build pygbag + déploiement GitHub Pages
```

---

## 🛠️ Stack technique

- **Python 3** + **Pygame** — moteur du jeu
- **NumPy** — génération procédurale des effets sonores
- **pygbag** — compilation Pygame → WebAssembly pour le web
- **GitHub Actions** — build et déploiement automatiques
- **GitHub Pages** — hébergement de la démo jouable

---

## 📄 Licence

Projet sous licence [MIT](LICENSE) — libre d'utilisation, de modification et de partage.

---

## 👤 Auteur

Développé par [Ton Nom] — n'hésite pas à ⭐ le dépôt si le projet te plaît !
