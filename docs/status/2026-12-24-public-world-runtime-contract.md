# Contrat public Universe / World : état et accessibilité

La source d'un pack est `universes/<universe>/universe.yaml` et les Worlds imbriqués. YAML, visibilité appliquée en base, release active, DNS, TLS, route HTTP et rendu interactif sont des couches différentes. Une publication n'autorise pas automatiquement un changement de réseau; elle ne doit pas rendre privé → public sans l'action explicite appropriée.

Pour une vérification publique anonyme sur konnaxion.com :
1. Lire `GET /api/control/universes/` et `GET /api/control/worlds/` du domaine canonique. Recenser uniquement les Universes/Worlds publics actifs; ne pas inspecter ceux qui sont privés par contournement.
2. Sur chaque sous-domaine, lire `GET /api/control/universes/<key>/` et contrôler key, visibility, status. Contrôler le frontend racine sans redirection hors origine.
3. Pour chaque World de ce catalogue, lire `GET /api/u/<universe>/w/<world>/runtime/` ; vérifier `architecture_lock=KX-UNIVERSES-1`, `universe.key`, `world.key`, et `release.id` correspondant au `current_release.id` du catalogue.
4. Les deux chemins Ethikos signalés peuvent être sondés s'ils appartiennent au catalogue actif public. Le statut HTTP seul ne suffit pas pour garantir les interactions navigateur.

Le Manager Capsule et l'outil de bureau Universe Worlds Manager utilisent les mêmes principes en lecture anonyme. Aucun changement de schéma, de visibilité, de seed, de release ou de migrations dans cette consolidation du 24 décembre. Les alias attendus sont des propositions de vérification, pas des autorisations DNS/Traefik. Respecter les ACL privées et garder les anciens aliases jusqu'à décision réseau explicite.
