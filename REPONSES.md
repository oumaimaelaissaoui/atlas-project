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