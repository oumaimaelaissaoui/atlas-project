"""Niveau 5 : un seul outil pour les trois sandboxes."""
import argparse

import requests

import datacenter
import inventaire
import routeur
import sante
from commun import ETUDIANT, PLAN_B, executer


def etape_routeur(action):
    """Lance une action sur le routeur sans bloquer la suite s'il est en panne."""
    try:
        action()
        return True
    except requests.exceptions.HTTPError as e:
        print(f"{routeur.nom_loopback()} : routeur indisponible "
              f"(HTTP {e.response.status_code})")
    except requests.exceptions.RequestException as e:
        print(f"{routeur.nom_loopback()} : routeur injoignable ({type(e).__name__})")
    return False


def deployer():
    print(f"Déploiement de l'application de l'étudiant {ETUDIANT}")
    print("1/3 Routeur : ", end="")
    routeur_ok = etape_routeur(routeur.creer)
    print("2/3 Datacenter : ", end="")
    session = datacenter.connexion()
    datacenter.deployer(session)
    print("3/3 Vérification :")
    if routeur_ok:
        routeur_ok = etape_routeur(routeur.verifier)
    nombre = datacenter.verifier(session)
    if PLAN_B:
        print("Plan B : simulation, rien n'est vérifié sur un équipement réel")
    elif routeur_ok and nombre == 5:
        print("Conforme (Loopback et 5 objets ACI relus)")
    else:
        print(f"Partiel : {nombre} objets ACI relus, "
              f"routeur {'vérifié' if routeur_ok else 'non vérifié'}")


def presence_loopback():
    if PLAN_B:
        print(f"{routeur.nom_loopback()} : [plan B] état inconnu, routeur non interrogé")
        return
    present = any(i["name"] == routeur.nom_loopback() for i in routeur.interfaces())
    print(f"{routeur.nom_loopback()} : {'présente' if present else 'absente'}")


def etat():
    etape_routeur(presence_loopback)
    if PLAN_B:
        print(f"{datacenter.nom_tenant()} : [plan B] état inconnu, APIC non interrogé")
        return
    session = datacenter.connexion()
    present = datacenter.nom_tenant() in datacenter.lister_tenants(session)
    print(f"{datacenter.nom_tenant()} : {'présent' if present else 'absent'}")


def nettoyer():
    etape_routeur(routeur.supprimer)
    datacenter.supprimer(datacenter.connexion())


COMMANDES = {
    "inventaire": (inventaire.main, "inventaire du campus, export CSV"),
    "sante": (sante.main, "rapport de santé du campus"),
    "deployer": (deployer, "crée la Loopback et le tenant ACI, puis vérifie"),
    "etat": (etat, "indique si la Loopback et le tenant sont présents"),
    "nettoyer": (nettoyer, "supprime la Loopback et le tenant"),
}


def main():
    analyseur = argparse.ArgumentParser(description="Outil NetOps Atlas")
    sous = analyseur.add_subparsers(dest="commande", required=True,
                                    metavar="commande")
    for nom, (_, aide) in COMMANDES.items():
        sous.add_parser(nom, help=aide, description=aide)
    executer(COMMANDES[analyseur.parse_args().commande][0])


if __name__ == "__main__":
    main()
