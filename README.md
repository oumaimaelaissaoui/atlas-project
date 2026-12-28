# Projet Atlas - étudiant E70

## Pannes des sandboxes
- 26/12/2026 vers 16:06 GMT, Catalyst Center (sandboxdnac2.cisco.com) :
  « 401 Unauthorized » sur POST /dna/system/api/v1/auth/token (Postman, curl)
  et « Login Failed » sur la page web, avec les identifiants de la page DevNet.
  Passage en mode plan B.
- Nouvel essai le 26/12/2026 à 17:23 GMT : toujours 401 Unauthorized.
- 26/12/2026 20:11 GMT, Catalyst 8000v : RESTCONF « 404 Not Found » (openresty).
- 26/12/2026, même sandbox : port 830 injoignable (TcpTestSucceeded False).
  Niveau 3 réalisé en plan B. À retester.
- 26/12/2026 au soir, Catalyst 8000v : toujours HTTP 404 pendant les tests de atlas.py.

- 26/12/2026 22:59 GMT : sandboxdnac.cisco.com (sans le 2) répond 200.
  Niveaux 0 à 2 retestés en réel.
- 28/12/2026, Catalyst 8000v (nouvelle réservation) : RESTCONF toujours
  « 404 Not Found » (openresty), port 830 injoignable. Plan B conservé.
- 28/12/2026, Catalyst 9000v Always On (essai de remplacement) : RESTCONF
  « 502 » ; port 830 ouvert mais « Error reading SSH protocol banner »
  (WinError 10054). Routeur conservé en plan B.
- ACI fonctionne en mode réel : voir captures/n5_demo.png et
  captures/n5_demo(2).png.
## Installation
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

## Configuration
Copier .env.exemple en .env, puis remplir le code étudiant (E70),
les adresses et les identifiants des sandboxes. Ne jamais publier .env.

## Commandes
python atlas.py -h           aide
python atlas.py inventaire   inventaire du campus (inventaire.csv)
python atlas.py sante        rapport de santé (rapport_sante.md)
python atlas.py deployer     crée la Loopback et le tenant, puis vérifie
python atlas.py etat         présence de la Loopback et du tenant
python atlas.py nettoyer     supprime la Loopback et le tenant

## Mode plan B
PLAN_B=1 dans .env : aucune requête envoyée, les lectures viennent du
dossier planb et les écritures sont simulées.