# Fiches de révision — distribution publique

Site : https://chrstphdm.github.io/revision-fiches-pages/

Ce dépôt héberge exclusivement les fichiers HTML destinés à la publication, sans historique de développement ni documents scolaires. Les exercices sont autonomes; les résultats éventuellement mémorisés restent dans le navigateur. Le numéro de version figure en bas de page.

## GitHub Pages

Dans Settings → Pages, sélectionner « Deploy from a branch », branche main, dossier /docs, puis enregistrer. L'index et les fiches utilisent des chemins relatifs; aucune compilation côté serveur. Le fichier .nojekyll désactive le traitement Jekyll.

## Mise à jour
1. Construire les exercices dans le projet de développement, puis contrôler chaque export individuellement (médias, droits, crédits, données personnelles, comportement réseau).
2. Sur une branche dédiée de ce dépôt, copier seulement les exports approuvés dans docs/fiches/<niveau>/<matière>/.
3. Mettre à jour publications.json avec titre, niveau, matière, description, chemin relatif, provenance, review: approved et SHA-256 du fichier (sha256sum).
4. Exécuter python3 scripts/catalogue.py, puis python3 scripts/catalogue.py --check. Vérifier les liens et ouvrir les exercices dans un navigateur.
5. Ouvrir une PR liée à l'issue. Après revue et fusion dans main, GitHub Pages republie automatiquement le dossier docs.

Ne jamais synchroniser tout le dossier dist, ni donner à un workflow public un accès au dépôt de développement. Le transfert se fait depuis le projet de développement.

## Livraisons

Une livraison complète arrive sur une branche dédiée `publish/vX.Y.Z`. L’import par `python3 scripts/livraison.py --importer DOSSIER` attend les HTML du manifeste, le fragment navigation.html et VERSION. Il refuse les fichiers supplémentaires et les retours en arrière. L’ajout d’une fiche exige toujours une approbation préalable.

GitHub Actions ouvre une issue et une PR. Relire le diff, vérifier les droits et attendre les contrôles avant fusion. Les notes destinées aux familles peuvent être ajoutées dans releases/vX.Y.Z.md. Sans ce fichier, les notes proviennent de l’historique public.

Après fusion, le contrôle compare les six HTML servis par Pages aux fichiers validés. La release publique contient une archive hors ligne et son empreinte SHA-256. Si Pages tarde à se mettre à jour, relancer « Vérifier les publications » sur main. Une release existante est conservée.

## Contrôle
Le manifeste vérifie que chaque fichier a été expressément approuvé et que ses octets sont ceux revus. Il ne prouve pas automatiquement le statut des droits, qui reste un contrôle humain.

## Thèmes et classes
Une entrée du manifeste peut inclure `themes: [{id, title}]`. Le catalogue génère un lien `?theme=<id>` pour les exports qui reconnaissent ces valeurs. Les identifiants sont stables, uniques par activité et utilisent uniquement des lettres minuscules, chiffres et tirets. Les classes sont ordonnées de CP à Terminale; seuls les contenus effectivement présents figurent au catalogue.

## Accueil illustré

Le gabarit `scripts/accueil.html` et les schémas de calcul sont intégrés dans le catalogue généré. Les entrées peuvent définir une invitation et une illustration. La carte et la photo sont reprises à partir des exports approuvés, avec leurs crédits. Une nouvelle image nécessite de vérifier sa licence et son empreinte dans le générateur.

La clé facultative `resumeKey` désigne la sauvegarde locale de l’Antiquité classique. Le sommaire n’écrit rien dans le stockage. Sur le Web, après une interruption, le lien ouvre la fiche avec un fragment de reprise indiquant uniquement le mode. La fiche vérifie à nouveau la séance. Depuis un fichier local, le stockage peut varier selon le navigateur et la reprise se fait depuis la fiche elle-même.

## Recette de la V2

Le pilote Collection reste accessible par `essais/antiquite-collection.html`. Son entrée avec `distribution: "pilot"` permet de vérifier ses octets sans proposer deux fiches d’histoire au catalogue. Conserver cette URL et les quatre URL du catalogue pour les favoris existants.

Après le contrôle du manifeste, lancer `python3 scripts/check-antiquite.py`, `python3 scripts/check-tables.py` puis `node scripts/check-parcours.cjs` avec Playwright 1.61.0 et Chromium. La variable CHROME permet de choisir le navigateur. Les parcours utilisent des profils temporaires. Vérifier également sur iPad la reprise, le zoom, le clavier et le changement d’orientation.

En cas de régression après mise en ligne, rétablir par PR la révision précédant la publication, manifeste compris. Vérifier les liens et les empreintes après le redéploiement. Conserver les données du navigateur.

## Navigation entre les fiches

Le fragment `scripts/navigation.html` accompagne les exports approuvés. Le générateur l’intègre dans l’accueil. Lors d’un changement de navigation, mettre à jour ensemble le fragment, les fiches et les empreintes, puis régénérer le catalogue. Le test de parcours compare l’ordre des destinations avec les cartes de l’accueil et contrôle la confirmation de sortie.

Pour naviguer hors ligne, conserver l’arborescence et ouvrir `index.html`. Une fiche téléchargée seule reste utilisable sans barre de navigation.

## Charte Collection et choix des thèmes

Pour une nouvelle publication, vérifier que les identifiants de `themes` correspondent aux liens du catalogue et aux illustrations du fichier autonome. Le générateur réutilise Jost et sa licence, les images de `theme-art` et les photographies d’histoire avec leurs crédits. La carte illustrée du catalogue est un lien. La sélection de plusieurs thèmes se fait dans la fiche.

Les vignettes de géographie et de mathématiques sont des dessins originaux inclus dans les fiches. Pour chaque thème, toucher le texte puis l’image et vérifier la destination, y compris depuis un dossier hors ligne. Contrôler aussi les crédits au bas de l’accueil. Garder les 39 questions de la fiche d’histoire principale, le pilote à 32 questions et les deux stockages distincts.
