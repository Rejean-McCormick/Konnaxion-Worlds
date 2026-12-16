# WorldReleases — clôture EkoH (2026-12-15)

Worlds est l'unique propriétaire des modèles, du provisionnement, de l'isolation
et des promotions. Konnaxion héberge les modèles EkoH et les migrations de son
domaine. La politique générique worlds_clone_rows=False conserve le schéma
mais exclut les lignes personnelles (déclarations, consentements et
ekoh_native_dossier_revision) lors du clonage. Une promotion n'est pas un clonage.

Le 8 décembre, la candidate 138 contenait les trois tables manquantes, sans
remplacer la release 132. Les 44 releases anciennes avaient des écarts de
migration et de référence ; un correctif transactionnel a été qualifié, puis
l'admission native a constaté le 12 décembre 63 releases actives déjà prêtes
(0 à planifier, 0 appliquées), et un readback du World 132.
Ce dernier rapport est la preuve de l'état à cette date, non une attestation
des releases historiques inactives ou d'un état futur.

Clôture : validate_release_schemas en lecture seule par release active, incluant
canaris, migrations, empreinte des références et isolation. Aucun rebuild,
changement de release active, DDL, clonage de données personnelles. Tout nouvel
écart doit être attribué à son propriétaire et corrigé explicitement.
