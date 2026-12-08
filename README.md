# Test d'identificació d'obres

Joc d'estudi per al test d'identificació (63 obres, art grec → art carolingi).

Obre `index.html` en qualsevol navegador (doble clic). Les fotos (3 per obra) es carreguen de
Wikimedia Commons, així que cal connexió a internet.

- **Estudi**: flashcards amb 3 fotos per obra; toca la foto per veure el nom i el període.
  Filtra per període i marca les obres que ja saps (es recorda al navegador).
- **Joc**: només la foto; escriu el nom i tria el període. Accents i petites faltes no compten.
  Al final, repassa i repeteix només els errors.
- **Llistat**: totes les obres per període.

Les fotos són de Wikimedia Commons (autor i llicència a cada imatge).

`tools/` conté els scripts que van buscar les imatges; `python3 tools/build.py tools/meta/*.json`
regenera les dades dins d'`index.html` a partir de `tools/works.json` i `tools/shortlist.json`.
