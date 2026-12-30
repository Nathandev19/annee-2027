#!/usr/bin/env python3
"""Envoie une vidéo sur la chaîne YouTube Brumeville et la programme.

    publier.py --verifier
    publier.py --video ep.mp4 --titre "..." --description texte.txt                    (reste privée)
    publier.py --video ep.mp4 --titre "..." --description texte.txt --le 2027-01-02T12:30+01:00
    publier.py --video ep.mp4 --titre "..." --description texte.txt --publique
    publier.py --etat IDVIDEO [--miniature image.jpg]

--miniature s'ajoute aussi à un envoi.

Les accès viennent des variables YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET et
YOUTUBE_REFRESH_TOKEN. Ce dépôt est public : ne jamais les écrire ici.
"""
import argparse
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

JETON = os.environ.get("YOUTUBE_TEST_JETON_URL", "https://oauth2.googleapis.com/token")
API = os.environ.get("YOUTUBE_TEST_API_URL", "https://www.googleapis.com")
CHAINE = "@brumeville.histoires"
MORCEAU = 8 * 1024 * 1024  # multiple de 256 Ko, imposé par YouTube


class SansRedirection(urllib.request.HTTPRedirectHandler):
    # YouTube répond 308 pour dire « morceau reçu, continue » : ce n'est pas une redirection.
    def redirect_request(self, *a, **k):
        return None


OUVRE = urllib.request.build_opener(SansRedirection)


def requete(methode, url, corps=None, entetes=None):
    r = urllib.request.Request(url, data=corps, method=methode, headers=entetes or {})
    try:
        with OUVRE.open(r, timeout=180) as rep:
            return rep.status, rep.headers, rep.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read()


def erreur(corps):
    # Seulement le motif : la réponse entière pourrait contenir un accès.
    try:
        d = json.loads(corps)
        e = d.get("error")
        return e.get("message") if isinstance(e, dict) else f"{e} : {d.get('error_description', '')}"
    except (ValueError, AttributeError):
        return "réponse illisible"


def jeton():
    noms = ("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET", "YOUTUBE_REFRESH_TOKEN")
    absents = [n for n in noms if not os.environ.get(n)]
    if absents:
        sys.exit("Variables absentes : " + ", ".join(absents))
    corps = urllib.parse.urlencode({
        "client_id": os.environ[noms[0]].strip(), "client_secret": os.environ[noms[1]].strip(),
        "refresh_token": os.environ[noms[2]].strip(), "grant_type": "refresh_token"}).encode()
    code, _, rep = requete("POST", JETON, corps, {"Content-Type": "application/x-www-form-urlencoded"})
    if code != 200:
        sys.exit(f"Connexion refusée par Google ({code}) : {erreur(rep)}")
    return json.loads(rep)["access_token"]


def lire(chemin, params, acces):
    code, _, rep = requete("GET", f"{API}/youtube/v3/{chemin}?{urllib.parse.urlencode(params)}",
                           entetes={"Authorization": f"Bearer {acces}"})
    if code != 200:
        sys.exit(f"YouTube a refusé {chemin} ({code}) : {erreur(rep)}")
    return json.loads(rep).get("items", [])


def verifier_chaine(acces):
    items = lire("channels", {"part": "snippet", "mine": "true"}, acces)
    nom = items[0]["snippet"].get("customUrl", "") if items else ""
    if nom.lower() != CHAINE:
        sys.exit(f"Mauvaise chaîne : {nom or 'aucune'} au lieu de {CHAINE}. Rien n'a été envoyé.")
    print("Chaîne :", items[0]["snippet"]["title"], nom)


def heure(texte):
    try:
        d = dt.datetime.fromisoformat(texte)
    except ValueError:
        sys.exit("Heure illisible, exemple : 2027-01-02T12:30+01:00")
    if d.tzinfo is None:
        sys.exit("Précise le fuseau dans --le, exemple : 2027-01-02T12:30+01:00")
    if d < dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=15):
        sys.exit("L'heure demandée est passée ou trop proche (15 minutes au moins).")
    return d.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def envoyer(a, acces, publication):
    statut = {"privacyStatus": "public" if a.publique else "private", "selfDeclaredMadeForKids": False}
    if publication:
        statut["publishAt"] = publication  # YouTube exige « private » jusqu'à l'heure dite
    if a.contenu_ia:
        statut["containsSyntheticMedia"] = True
    with open(a.description, encoding="utf-8") as f:
        description = f.read().strip()
    corps = json.dumps({
        "snippet": {"title": a.titre, "description": description, "categoryId": "24",
                    "defaultLanguage": "fr", "defaultAudioLanguage": "fr"},
        "status": statut}).encode()
    taille = os.path.getsize(a.video)
    code, ent, rep = requete(
        "POST", f"{API}/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", corps,
        {"Authorization": f"Bearer {acces}", "Content-Type": "application/json; charset=UTF-8",
         "X-Upload-Content-Length": str(taille), "X-Upload-Content-Type": "video/mp4"})
    if code != 200:
        sys.exit(f"Envoi refusé ({code}) : {erreur(rep)}")
    url, debut, essais = ent["Location"], 0, 0
    with open(a.video, "rb") as f:
        while True:
            f.seek(debut)
            bloc = f.read(MORCEAU)
            plage = f"bytes {debut}-{debut + len(bloc) - 1}/{taille}" if bloc else f"bytes */{taille}"
            try:
                code, ent, rep = requete("PUT", url, bloc, {"Content-Range": plage})
                if code >= 500:  # demander où YouTube en est au lieu de tout renvoyer
                    raise OSError(f"erreur {code}")
            except OSError as e:
                essais += 1
                if essais > 6:
                    sys.exit(f"Envoi interrompu ({e}). Vérifie YouTube Studio avant de relancer.")
                time.sleep(min(2 ** essais, 30))
                try:
                    code, ent, rep = requete("PUT", url, b"", {"Content-Range": f"bytes */{taille}"})
                except OSError:
                    continue
            if code in (200, 201):
                return json.loads(rep)["id"]
            if code == 308:
                recu = ent.get("Range")
                suivant = int(recu.split("-")[1]) + 1 if recu else 0
                if suivant > debut:
                    essais = 0
                debut = suivant
                print(f"  {100 * debut // taille} %", flush=True)
            elif code < 500:
                sys.exit(f"Envoi refusé en cours de route ({code}) : {erreur(rep)}")


def miniature(ident, chemin, acces):
    # Pour un Short, YouTube n'accepte la miniature qu'une fois la vidéo traitée.
    with open(chemin, "rb") as f:
        image = f.read()
    genre = "image/png" if image.startswith(b"\x89PNG") else "image/jpeg"
    for _ in range(20):
        items = lire("videos", {"part": "status", "id": ident}, acces)
        if items and items[0]["status"].get("uploadStatus") == "processed":
            break
        time.sleep(20)
    code, _, rep = requete("POST", f"{API}/upload/youtube/v3/thumbnails/set?uploadType=media&videoId={ident}", image,
                           {"Authorization": f"Bearer {acces}", "Content-Type": genre})
    # La vidéo est déjà en ligne : on signale l'échec sans arrêter, pour ne jamais la renvoyer.
    print("Miniature en place." if code == 200 else f"MINIATURE REFUSÉE ({code}) : {erreur(rep)}")


def etat(ident, acces):
    items = lire("videos", {"part": "snippet,status,processingDetails", "id": ident}, acces)
    if not items:
        sys.exit("YouTube ne trouve pas cette vidéo.")
    v = items[0]
    s = v["status"]
    print(json.dumps({"lien": f"https://youtube.com/shorts/{ident}", "titre": v["snippet"]["title"],
                      "visibilite": s.get("privacyStatus"), "programmee_utc": s.get("publishAt"),
                      "etat": s.get("uploadStatus"), "refus": s.get("rejectionReason"),
                      "pour_enfants": s.get("madeForKids")}, ensure_ascii=False, indent=1))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--verifier", action="store_true")
    p.add_argument("--etat")
    p.add_argument("--video")
    p.add_argument("--titre")
    p.add_argument("--description", help="fichier texte")
    p.add_argument("--miniature", help="image JPG ou PNG")
    p.add_argument("--contenu-ia", action="store_true", help="déclarer un contenu réaliste modifié ou généré")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--le")
    g.add_argument("--publique", action="store_true")
    a = p.parse_args()
    if not (a.verifier or a.etat):
        if not (a.video and a.titre and a.description):
            p.error("--video, --titre et --description sont nécessaires")
        if len(a.titre) > 100 or "<" in a.titre or ">" in a.titre:
            p.error("titre : 100 caractères au plus, sans < ni >")
    for chemin in (a.video, a.description, a.miniature):
        if chemin and not os.path.isfile(chemin):
            p.error(f"fichier introuvable : {chemin}")
    publication = heure(a.le) if a.le else None
    acces = jeton()
    verifier_chaine(acces)
    if a.verifier:
        return
    ident = a.etat or envoyer(a, acces, publication)
    print("Vidéo :", ident, flush=True)
    if a.miniature:
        miniature(ident, a.miniature, acces)
    etat(ident, acces)


if __name__ == "__main__":
    main()
