"""Niveau 2 : rapport de santé du campus (Catalyst Center)."""
from datetime import datetime

from commun import DOSSIER, executer
from inventaire import equipements, jeton, lire

SEUIL_SANTE = 80
TYPES_CLIENTS = {"ALL": "Tous", "WIRED": "Filaires", "WIRELESS": "Sans fil"}


def sante_reseau(token):
    """Santé globale du réseau."""
    return lire("/dna/intent/api/v1/network-health", token,
                "dnac_network_health.json")[0]


def sante_clients(token):
    """Santé des clients : une entrée par type (ALL, WIRED, WIRELESS)."""
    return lire("/dna/intent/api/v1/client-health", token,
                "dnac_client_health.json")[0]["scoreDetail"]


def incidents_ouverts(token):
    """Incidents non résolus, triés de P1 à P4."""
    liste = lire("/dna/intent/api/v1/issues", token, "dnac_issues.json")
    ouverts = [i for i in liste if i.get("status") != "resolved"]
    return sorted(ouverts, key=lambda i: i.get("priority") or "P9")


def alertes(reseau, appareils, incidents):
    """Construit la liste des trois types d'alertes."""
    messages = []
    score = reseau["healthScore"]
    if score < SEUIL_SANTE:
        messages.append(f"Santé du réseau à {score}, sous le seuil de {SEUIL_SANTE}")
    injoignables = [e.get("hostname") or "-" for e in appareils
                    if e.get("reachabilityStatus") != "Reachable"]
    if injoignables:
        messages.append("Équipements injoignables : " + ", ".join(injoignables))
    graves = [i for i in incidents
              if i.get("status") == "active" and i.get("priority") in ("P1", "P2")]
    if graves:
        messages.append(f"{len(graves)} incident(s) actif(s) de priorité P1 ou P2")
    return messages


def rapport(reseau, appareils, clients, incidents):
    """Met les données en forme en Markdown."""
    l = [f"# État du campus Atlas · {datetime.now():%d/%m/%Y %H:%M}", "", "## Alertes"]
    l += [f"- {a}" for a in alertes(reseau, appareils, incidents)] or ["- Aucune alerte"]

    l += ["", "## Équipements", "",
          f"Score de santé : {reseau['healthScore']} "
          f"(bonne santé : {reseau.get('goodCount', '-')}, "
          f"moyenne : {reseau.get('fairCount', '-')}, "
          f"mauvaise : {reseau.get('badCount', '-')})", "",
          "| Nom | Adresse IP | État |", "|---|---|---|"]
    l += [f"| {e.get('hostname') or '-'} | {e.get('managementIpAddress') or '-'} "
          f"| {e.get('reachabilityStatus') or '-'} |" for e in appareils]

    l += ["", "## Clients", "", "| Type | Nombre | Score |", "|---|---|---|"]
    for c in clients:
        nom = c["scoreCategory"]["value"]
        score = c.get("scoreValue", -1)
        l.append(f"| {TYPES_CLIENTS.get(nom, nom)} | {c.get('clientCount', 0)} "
                 f"| {'aucun client' if score == -1 else score} |")

    l += ["", "## Incidents ouverts", ""]
    l += [f"- **{i.get('priority', '-')}** : {i.get('name', '-')}"
          for i in incidents] or ["- Aucun incident ouvert"]
    return "\n".join(l) + "\n"


def main():
    token = jeton()
    texte = rapport(sante_reseau(token), equipements(token),
                    sante_clients(token), incidents_ouverts(token))
    (DOSSIER / "rapport_sante.md").write_text(texte, encoding="utf-8")
    print(texte)
    print("Fichier créé : rapport_sante.md")


if __name__ == "__main__":
    executer(main)
