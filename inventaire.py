"""Niveau 1 : inventaire des équipements du campus (Catalyst Center)."""
import csv

import requests

from commun import DELAI, DOSSIER, PLAN_B, VERIFIER_TLS, executer, param, planb

# (titre de la colonne, clé dans le JSON)
COLONNES = [
    ("Nom", "hostname"),
    ("Adresse IP", "managementIpAddress"),
    ("Modèle", "platformId"),
    ("Version", "softwareVersion"),
    ("État", "reachabilityStatus"),
]


def jeton():
    """Demande un jeton d'authentification à Catalyst Center."""
    if PLAN_B:
        return planb("dnac_token.json")["Token"]
    r = requests.post(f"{param('DNAC_URL')}/dna/system/api/v1/auth/token",
                      auth=(param("DNAC_USER"), param("DNAC_PASSWORD")),
                      verify=VERIFIER_TLS, timeout=DELAI)
    r.raise_for_status()
    return r.json()["Token"]


def lire(chemin, token, fichier_planb):
    """Envoie un GET et renvoie le contenu de la clé 'response'."""
    if PLAN_B:
        return planb(fichier_planb)["response"]
    r = requests.get(f"{param('DNAC_URL')}{chemin}",
                     headers={"X-Auth-Token": token},
                     verify=VERIFIER_TLS, timeout=DELAI)
    r.raise_for_status()
    return r.json()["response"]


def equipements(token):
    """Renvoie la liste des équipements du réseau."""
    return lire("/dna/intent/api/v1/network-device", token,
                "dnac_network_device.json")


def afficher(lignes):
    """Affiche le tableau dans le terminal."""
    titres = [titre for titre, _ in COLONNES]
    tableau = [titres] + lignes
    largeurs = [max(len(ligne[i]) for ligne in tableau) for i in range(len(titres))]
    for ligne in tableau:
        print("  ".join(v.ljust(l) for v, l in zip(ligne, largeurs)))


def exporter(lignes, nom="inventaire.csv"):
    """Écrit le CSV avec ';' (utf-8-sig : accents corrects dans Excel)."""
    with open(DOSSIER / nom, "w", newline="", encoding="utf-8-sig") as f:
        ecrivain = csv.writer(f, delimiter=";")
        ecrivain.writerow([titre for titre, _ in COLONNES])
        ecrivain.writerows(lignes)


def main():
    liste = equipements(jeton())
    lignes = [[str(e.get(cle) or "-") for _, cle in COLONNES] for e in liste]
    afficher(lignes)
    exporter(lignes)
    print(f"\n{len(lignes)} équipements · fichier : inventaire.csv")


if __name__ == "__main__":
    executer(main)
