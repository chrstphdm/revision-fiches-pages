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
