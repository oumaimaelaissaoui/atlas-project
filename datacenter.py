"""Niveau 4 : déployer le tenant de l'étudiant sur l'APIC (Cisco ACI)."""
import sys

import requests

from commun import (DELAI, ETUDIANT, PLAN_B, VERIFIER_TLS, executer,
                    numero_etudiant, param, planb)

TYPES = {"fvAEPg": "EPG", "fvBD": "Bridge domain", "fvCtx": "VRF", "vzBrCP": "Contrat"}


def nom_tenant():
    return f"Atlas-{ETUDIANT}"


def url(chemin):
    return param("APIC_URL") + chemin


def connexion():
    """Ouvre une session : l'APIC renvoie le cookie APIC-cookie."""
    s = requests.Session()
    if PLAN_B:
        return s
    identifiants = {"aaaUser": {"attributes": {"name": param("APIC_USER"),
                                               "pwd": param("APIC_PASSWORD")}}}
    r = s.post(url("/api/aaaLogin.json"), json=identifiants,
               verify=VERIFIER_TLS, timeout=DELAI)
    r.raise_for_status()
    return s


def lire(s, chemin, fichier_planb):
    """GET sur l'APIC, renvoie la liste 'imdata'."""
    if PLAN_B:
        return planb(fichier_planb)["imdata"]
    r = s.get(url(chemin), verify=VERIFIER_TLS, timeout=DELAI)
    r.raise_for_status()
    return r.json()["imdata"]


def lister_tenants(s):
    liste = lire(s, "/api/class/fvTenant.json", "aci_tenants.json")
    return [o["fvTenant"]["attributes"]["name"] for o in liste]


def objet(classe, enfants=None, **attributs):
    """Construit un objet ACI : {classe: {attributes, children}}."""
    contenu = {"attributes": attributs}
    if enfants:
        contenu["children"] = enfants
    return {classe: contenu}


def modele_tenant():
    """Tenant complet, objets enfants compris."""
    bd = objet("fvRsBd", tnFvBDName="bd-boutique")
    return objet("fvTenant", name=nom_tenant(),
                 descr=f"Projet NetOps, etudiant {ETUDIANT}", enfants=[
        objet("fvCtx", name="vrf-prod"),
        objet("fvBD", name="bd-boutique", enfants=[
            objet("fvRsCtx", tnFvCtxName="vrf-prod"),
            objet("fvSubnet", ip=f"10.{100 + numero_etudiant()}.1.1/24")]),
        objet("vzFilter", name="postgresql", enfants=[
            objet("vzEntry", name="tcp-5432", etherT="ip", prot="tcp",
                  dFromPort="5432", dToPort="5432")]),
        objet("vzBrCP", name="web-vers-db", enfants=[
            objet("vzSubj", name="sql", enfants=[
                objet("vzRsSubjFiltAtt", tnVzFilterName="postgresql")])]),
        objet("fvAp", name="boutique", enfants=[
            objet("fvAEPg", name="web", enfants=[
                bd, objet("fvRsCons", tnVzBrCPName="web-vers-db")]),
            objet("fvAEPg", name="db", enfants=[
                bd, objet("fvRsProv", tnVzBrCPName="web-vers-db")])])])


def lister(s):
    noms = lister_tenants(s)
    print(f"{len(noms)} tenants sur l'APIC : {', '.join(noms)}")


def deployer(s):
    """Un seul POST. Renvoie 'créé' ou 'déjà là'."""
    if PLAN_B:
        print(f"{nom_tenant()} : [plan B] POST simulé, aucune requête envoyée")
        return "simulé"
    etat = "déjà là" if nom_tenant() in lister_tenants(s) else "créé"
    r = s.post(url("/api/mo/uni.json"), json=modele_tenant(),
               verify=VERIFIER_TLS, timeout=DELAI)
    r.raise_for_status()
    print(f"{nom_tenant()} : déployé, {etat} (HTTP {r.status_code})")
    return etat


def verifier(s):
    """Relit le tenant et affiche chaque objet. Renvoie le nombre d'objets."""
    if PLAN_B:
        print("[plan B] contenu enregistré pour l'étudiant", ETUDIANT, ":")
    objets = lire(s, f"/api/mo/uni/tn-{nom_tenant()}.json?query-target=subtree"
                     "&target-subtree-class=fvCtx,fvBD,fvAEPg,vzBrCP",
                  "aci_tenant_contenu.json")
    if not objets:
        raise SystemExit(f"{nom_tenant()} : absent")
    for o in objets:
        for classe, contenu in o.items():
            print(f"  {TYPES.get(classe, classe)} {contenu['attributes']['name']}")
    return len(objets)


def supprimer(s):
    if PLAN_B:
        print(f"{nom_tenant()} : [plan B] DELETE simulé, aucune requête envoyée")
        return "simulé"
    if nom_tenant() not in lister_tenants(s):
        print(f"{nom_tenant()} : déjà absent")
        return "déjà absent"
    r = s.delete(url(f"/api/mo/uni/tn-{nom_tenant()}.json"),
                 verify=VERIFIER_TLS, timeout=DELAI)
    r.raise_for_status()
    print(f"{nom_tenant()} : supprimé (HTTP {r.status_code})")
    return "supprimé"


ACTIONS = {"lister": lister, "deployer": deployer,
           "verifier": verifier, "supprimer": supprimer}


def main(choix):
    session = connexion()
    for action in choix:
        ACTIONS[action](session)


if __name__ == "__main__":
    choix = sys.argv[1:] or ["lister", "deployer", "verifier"]
    if any(a not in ACTIONS for a in choix):
        raise SystemExit("Actions possibles : " + ", ".join(ACTIONS))
    executer(main, choix)
