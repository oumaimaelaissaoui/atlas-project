# Réponses - étudiant E70

## Niveau 1

1. timeout limite le temps d'attente d'une réponse (15 s ici).
Sans lui, le script peut rester bloqué indéfiniment si la sandbox
ne répond plus.

2. raise_for_status() déclenche une exception HTTPError si le code
de retour est une erreur (4xx ou 5xx), par exemple 401 ou 404.
Sinon, il ne fait rien et le script continue.

3. Dans .env, les mots de passe ne sont pas dans le code ni dans Git
(.env est exclu par .gitignore). On peut aussi les changer sans
modifier le code.

4. Avec verify=False, l'identité du serveur n'est pas vérifiée. Un
attaquant placé entre nous et le serveur (homme du milieu) peut se
faire passer pour lui et voler le mot de passe ou le jeton.                                                  
## Niveau 2

1. Non. network-health donne une liste avec le score global,
client-health imbrique les données (response > scoreDetail >
scoreCategory.value) et issues donne une liste d'incidents.
La plus difficile est client-health, à cause de cette imbrication.

2. Le script fait 5 requêtes : 1 POST pour le jeton et 4 GET
(équipements, santé réseau, santé clients, incidents). Pour un
lancement toutes les 5 minutes : réutiliser le jeton tant qu'il est
valide (environ 1 h) et envoyer les 4 GET en parallèle.

3. SNMP interroge les équipements un par un et donne des valeurs
brutes. Catalyst Center centralise les données et fournit, par une
API en JSON, des scores de santé et des incidents déjà classés
par priorité.