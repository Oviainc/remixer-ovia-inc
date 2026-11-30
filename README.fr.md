# Remixer — OVIA Inc

**Déposez jusqu'à 3 chansons, écrivez la direction, recevez une version entièrement nouvelle.**

Remixer est une petite application web doublée d'un moteur neuronal. La page
reçoit jusqu'à trois chansons de référence (fichiers audio) et une direction
en texte. Le moteur construit une mélodie de référence à partir des passages
les plus forts des chansons déposées et génère un tout nouveau morceau avec
le modèle MusicGen Melody de Meta, guidé par cette mélodie et par la
direction. Rien n'est échantillonné ni copié : le résultat est une nouvelle
interprétation, livrée en MP3 téléchargeable.

Édition anglaise : [README.md](README.md) · Édition espagnole : [README.es.md](README.es.md)

## Fonctionnement

1. **Référence** : chaque chanson déposée est analysée et ses 30 secondes les
   plus fortes sont gardées. Jusqu'à trois chansons sont jointes, dans
   l'ordre, en une seule mélodie de référence.
2. **Génération** : `facebook/musicgen-melody` rend un nouveau morceau à
   partir de la direction, en suivant la mélodie de référence. Si ce modèle
   ne peut pas se charger sur la machine (mémoire faible), le moteur bascule
   sur `facebook/musicgen-small` en mode continuation audio à partir de la
   référence.
3. **Livraison** : la page fait écouter le résultat dans le navigateur et
   propose le MP3 en téléchargement.

## Lancement

```bash
pip install -r requirements.txt   # torch (CPU) + audiocraft
python3 server.py                 # page + moteur sur http://127.0.0.1:8765
```

Ouvrez la page, ajoutez de 1 à 3 chansons, écrivez une direction, appuyez sur
le bouton. Le rendu se fait localement sur la machine qui roule le serveur;
sur une machine sans carte graphique, un rendu de 30 secondes prend du temps.
Un seul rendu à la fois.

En ligne de commande, sans la page :

```bash
python3 engine.py chanson1.mp3 chanson2.mp3 --prompt "techno dure avec rebond, plus lumineuse et plus dure" --duration 30 --out output/remix
```

## Fichiers

- `index.html` — la page (sélecteur anglais, français, espagnol intégré)
- `server.py` — sert la page et lance les rendus (`POST /remix`)
- `engine.py` — le moteur de remix neuronal (MusicGen Melody, repli small)
- `requirements.txt` — dépendances Python

- **Les directions sont acceptées telles qu'écrites.** Les noms d'artistes, les références de style et toute autre direction passent au modèle tels quels; l'application ne bloque ni ne réécrit les directions.
## Limites honnêtes

- La qualité vient du modèle, et le modèle mélodie est la route la plus forte
  qui roule sur une machine modeste. Une machine avec carte graphique rend
  plus vite et peut rouler les plus gros modèles.
- Les rendus sont courts (jusqu'à 30 s par passe sur cette configuration).
  Les pièces plus longues se construisent en enchaînant les passes.
- Les poids des modèles sont ceux de Meta, sous leur propre licence
  (CC BY-NC 4.0 pour les poids MusicGen); ce code est MIT. Ne vendez pas de
  sortie produite avec les poids d'origine sans vérifier cette licence.

## Licence

MIT pour le code de ce dépôt. Les poids des modèles ne sont pas inclus et
gardent leurs propres conditions.
