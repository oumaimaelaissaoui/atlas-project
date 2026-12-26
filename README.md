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