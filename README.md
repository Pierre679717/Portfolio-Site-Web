# Portfolio de Pierre Manouan

Développeur Angular en formation, en route vers Java et COBOL.

**Site en ligne :** https://pierre679717.github.io/

Pendant le chargement, une courte introduction s'affiche et une aquarelle du Pont-Neuf se peint. Un clic, une touche ou un défilement la passe.
Elle ne se lance pas si le visiteur a demandé moins d'animations dans son système.

## Technologies

HTML, CSS et JavaScript, sans framework ni étape de build. Hébergement : GitHub Pages.

## Structure

```
index.html        contenu de la page
css/style.css     mise en forme, couleurs dans :root
js/main.js        introduction et démo du prix
assets/fonts/     polices Newsreader et Hanken Grotesk (licence OFL)
assets/img/       aquarelles, captures, icône, image de partage
tools/paint.py    script qui génère les aquarelles
docs/HANDOFF.md   état du projet et prochaines étapes
```

## Lancer le site en local

```bash
python3 -m http.server 8000
```

Puis ouvrir http://localhost:8000.

## Images

Les aquarelles sont générées par un script Python (NumPy et OpenCV) écrit avec l'aide de Claude.
