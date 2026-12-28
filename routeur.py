"""Niveau 3 : lire et configurer le routeur IOS XE (RESTCONF et NETCONF).

En mode plan B, aucune requête n'est envoyée : les lectures viennent du dossier
planb et les écritures sont simulées (et signalées comme telles).
"""
import sys
from xml.dom import minidom

import requests

from commun import (DELAI, ETUDIANT, PLAN_B, VERIFIER_TLS, executer,
                    numero_etudiant, param, planb)

ENTETES = {"Accept": "application/yang-data+json",
           "Content-Type": "application/yang-data+json"}
MASQUE = "255.255.255.255"


def nom_loopback():
    return f"Loopback{100 + numero_etudiant()}"


def adresse_loopback():
    return f"10.100.{numero_etudiant()}.1"


def description():
    return f"Projet Atlas - etudiant {ETUDIANT}"


def requete(methode, chemin, **options):
    """Envoie une requête RESTCONF au routeur."""
    url = (f"https://{param('XE_HOST')}:{param('XE_RESTCONF_PORT', '443')}"
           f"/restconf/data/{chemin}")
    return requests.request(methode, url, headers=ENTETES,
                            auth=(param("XE_USER"), param("XE_PASSWORD")),
                            verify=VERIFIER_TLS, timeout=DELAI, **options)


def chemin_loopback():
    return f"ietf-interfaces:interfaces/interface={nom_loopback()}"


def nom_routeur():
    if PLAN_B:
        donnees = planb("restconf_hostname.json")
    else:
        r = requete("GET", "Cisco-IOS-XE-native:native/hostname")
        r.raise_for_status()
        donnees = r.json()
    return donnees["Cisco-IOS-XE-native:hostname"]


def interfaces():
    if PLAN_B:
        donnees = planb("restconf_interfaces.json")
    else:
        r = requete("GET", "ietf-interfaces:interfaces")
        r.raise_for_status()
        donnees = r.json()
    return donnees["ietf-interfaces:interfaces"]["interface"]


def adresse(interface):
    liste = interface.get("ietf-ip:ipv4", {}).get("address", [])
    return f"{liste[0]['ip']}/{liste[0]['netmask']}" if liste else "-"


def lire():
    print(f"Routeur : {nom_routeur()}")
    print(f"{'Interface':<20}{'Adresse':<34}{'Active':<8}Description")
    for i in interfaces():
        print(f"{i['name']:<20}{adresse(i):<34}{str(i.get('enabled')):<8}"
              f"{i.get('description', '-')}")


def creer():
    corps = {"ietf-interfaces:interface": {
        "name": nom_loopback(),
        "description": description(),
        "type": "iana-if-type:softwareLoopback",
        "enabled": True,
        "ietf-ip:ipv4": {"address": [{"ip": adresse_loopback(), "netmask": MASQUE}]},
    }}
    if PLAN_B:
        print(f"{nom_loopback()} : [plan B] PUT simulé, aucune requête envoyée")
        return
    r = requete("PUT", chemin_loopback(), json=corps)
    r.raise_for_status()
    etat = "créée" if r.status_code == 201 else "déjà là"
    print(f"{nom_loopback()} : {etat} (HTTP {r.status_code})")



def verifier():
    attendu = f"{adresse_loopback()}/{MASQUE}"

    for i in interfaces():
        if (
            i["name"] == nom_loopback()
            and adresse(i) == attendu
            and i.get("description", "") == description()
        ):
            print(
                f"Vérification : {i['name']} {attendu} "
                f"« {i.get('description', '')} »"
            )
            if PLAN_B:
                print("[plan B] Vérification effectuée sur les données enregistrées.")
            return

    raise SystemExit(
        f"Vérification échouée : {nom_loopback()} absente "
        "ou données incorrectes"
    )



def netconf():
    if PLAN_B:
        print("[plan B] réponse NETCONF enregistrée (exemple E07) :")
        texte = planb("netconf_loopback.xml")
    else:
        from ncclient import manager
        filtre = ('<interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">'
                  f"<interface><name>{nom_loopback()}</name></interface></interfaces>")
        try:
            with manager.connect(host=param("XE_HOST"),
                                 port=int(param("XE_NETCONF_PORT", "830")),
                                 username=param("XE_USER"),
                                 password=param("XE_PASSWORD"),
                                 hostkey_verify=VERIFIER_TLS, timeout=DELAI,
                                 device_params={"name": "iosxe"}) as session:
                texte = session.get_config(source="running",
                                           filter=("subtree", filtre)).xml
        except Exception as erreur:
            raise SystemExit(f"NETCONF impossible : {erreur}")
    lisible = minidom.parseString(texte.encode("utf-8")).toprettyxml(indent="  ")
    print("\n".join(l for l in lisible.splitlines() if l.strip()))


def supprimer():
    if PLAN_B:
        print(f"{nom_loopback()} : [plan B] DELETE simulé, aucune requête envoyée")
        return
    r = requete("DELETE", chemin_loopback())
    if r.status_code == 404:
        # On confirme par une lecture : un 404 peut aussi venir d'une panne
        if any(i["name"] == nom_loopback() for i in interfaces()):
            r.raise_for_status()
        print(f"{nom_loopback()} : déjà absente")
        return
    r.raise_for_status()
    print(f"{nom_loopback()} : supprimée (HTTP {r.status_code})")


ACTIONS = {"lire": lire, "creer": creer, "verifier": verifier,
           "netconf": netconf, "supprimer": supprimer}

if __name__ == "__main__":
    choix = sys.argv[1:] or ["lire", "creer", "verifier", "netconf"]
    for action in choix:
        if action not in ACTIONS:
            raise SystemExit("Actions possibles : " + ", ".join(ACTIONS))
    for action in choix:
        executer(ACTIONS[action])
