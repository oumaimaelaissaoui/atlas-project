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
## Niveau 3 (plan B : réponses 1 et 4 théoriques, non observées)

1. Le premier creer doit renvoyer 201 Created (ressource créée),
le second 204 No Content (elle existe déjà et elle est remplacée).

2. PUT crée ou remplace la ressource à l'URL donnée. PATCH modifie
seulement les champs envoyés. POST crée un enfant sous la ressource
parente et échoue s'il existe déjà.

3. Oui, c'est le même modèle YANG (ietf-interfaces avec ietf-ip).
Seuls le codage (JSON ou XML) et le protocole changent.

4. On attend : interface Loopback170, la description du projet et
ip address 10.100.70.1 255.255.255.255.