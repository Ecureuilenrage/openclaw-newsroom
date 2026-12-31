"""La version complète d'une édition en newsletter, envoyée depuis l'adresse de Bob à une seule adresse.

L'adresse et le mot de passe restent sur le serveur, jamais dans ce dépôt.
La newsletter est volontairement légère. Free a refusé les éditions les plus lourdes, celles qui
contenaient aussi la liste de tous les articles non retenus. Cette liste reste dans le vault."""
import email.message, email.policy, email.utils, html, json, os, re, smtplib, ssl
from pathlib import Path

EXPEDITEUR = "bob@exoniq.io"
SERVEUR = "smtp.ionos.fr"
ICI = Path(__file__).resolve().parent
if ICI.parent.name == "workspace":   # chez Bob, dans sa boîte Docker
    MOT_DE_PASSE = Path.home() / ".config/himalaya/password"
    REGLAGE = ICI / "donnees/mail.json"
else:
    MOT_DE_PASSE = Path.home() / ".config/bob-mail-password"
    REGLAGE = Path.home() / "bob-journal/mail.json"
ACCENTS = {"veille": "#0f766e", "news13": "#1f4fa3", "news19": "#1f4fa3", "presidentielle": "#3f4654", "politique": "#3f4654"}
LIEN = re.compile(r"\[([^\]]*)\]\((https?://[^)\s]+)\)")
POLICE = "font-family:-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;"


def destinataire():
    try:
        return json.loads(REGLAGE.read_text())["a"]
    except (OSError, ValueError, KeyError):
        return None


def regler(adresse):
    if not re.fullmatch(r"[^@\s<>,;]+@[^@\s<>,;]+\.[a-zA-Z]{2,}", adresse):
        raise SystemExit("Cette adresse ne semble pas valide.")
    REGLAGE.parent.mkdir(exist_ok=True)
    REGLAGE.write_text(json.dumps({"a": adresse}))


def en_ligne(texte):
    """Gras, italique et liens. Tout le reste est échappé."""
    morceaux, fin = [], 0
    def style(t):
        t = html.escape(t)
        t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
        return re.sub(r"\*(.+?)\*", r"<i>\1</i>", t)
    for m in LIEN.finditer(texte):
        morceaux += [style(texte[fin:m.start()]),
                     f'<a class="l" href="{html.escape(m[2])}" style="color:#1f4fa3;">{html.escape(m[1])}</a>']
        fin = m.end()
    return "".join(morceaux + [style(texte[fin:])])


def medias(ligne):
    """Une ligne qui ne contient que des liens devient une rangée de boutons, faciles à toucher sur téléphone."""
    sorties = []
    for bout in ligne.split(" · "):
        m = LIEN.match(bout)
        sorties.append(f'<a class="m" href="{html.escape(m[2])}" style="display:inline-block;margin:0 6px 8px 0;padding:6px 11px;'
                       f'border:1px solid #cfd5df;border-radius:6px;color:#1f4fa3;text-decoration:none;font-size:14px;line-height:20px;">'
                       f'{html.escape(m[1])}<span class="g" style="color:#5b6472;">{html.escape(bout[m.end():])}</span></a>')
    return f'<div style="margin:0 0 4px;">{"".join(sorties)}</div>'


def que_des_liens(ligne):
    return all(LIEN.match(b) for b in ligne.split(" · "))


def en_html(md, accent):
    """Traduit le texte produit par journal.py, qui n'emploie que ces quelques formes."""
    sorties, sommaire, compact = [], [], False
    for bloc in re.split(r"\n{2,}", md.strip()):
        lignes = bloc.split("\n")
        while lignes:
            l = lignes.pop(0)
            if l.startswith("## "):
                nom = l[3:]
                compact = nom.startswith("Tout le reste")
                sommaire.append(nom)
                sorties.append(f'<h2 id="s{len(sommaire)}" class="t" style="margin:36px 0 14px;padding:0 0 8px;border-bottom:3px solid {accent};'
                               f'font-size:22px;line-height:28px;color:#171a21;">{en_ligne(nom)}</h2>')
            elif l.startswith("### "):
                sorties.append(f'<h3 class="t" style="margin:24px 0 6px;font-size:18px;line-height:25px;color:#171a21;">{en_ligne(l[4:])}</h3>')
            elif l.startswith("| "):
                rangs = [l] + [lignes.pop(0) for _ in range(len(lignes)) if lignes[0].startswith("|")]
                cases = [[c.strip() for c in r.strip("| ").split("|")] for r in rangs if "---" not in r]
                sorties.append('<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="font-size:15px;">' + "".join(
                    "<tr>" + "".join(f'<td class="b" style="padding:7px 0;border-bottom:1px solid #e3e6ec;{"font-weight:bold;" if not i else ""}'
                                     f'{"text-align:right;" if j else ""}">{en_ligne(c)}</td>' for j, c in enumerate(r)) + "</tr>"
                    for i, r in enumerate(cases)) + "</table>")
            elif l.startswith("- "):
                if lignes and lignes[0].startswith("  ") and que_des_liens(lignes[0].strip()):
                    sorties.append(f'<div style="margin:0 0 14px;"><p style="margin:0 0 6px;">{en_ligne(l[2:])}</p>{medias(lignes.pop(0).strip())}</div>')
                else:
                    taille = "font-size:14px;line-height:20px;" if compact else ""
                    sorties.append(f'<p style="margin:0 0 9px;padding-left:12px;{taille}">{en_ligne(l[2:])}</p>')
            elif que_des_liens(l):
                sorties.append(medias(l))
            elif l.strip():
                sorties.append(f'<p style="margin:0 0 9px;">{en_ligne(l)}</p>')
    return "\n".join(sorties), sommaire


def page(nom, titre, jour, md, sujets):
    accent = ACCENTS[nom]
    corps, sommaire = en_html(md, accent)
    apercu = html.escape(". ".join(sujets[:4])[:160])
    menu = " &nbsp;·&nbsp; ".join(f'<a class="l" href="#s{n}" style="color:#1f4fa3;white-space:nowrap;">{html.escape(re.sub(r" [(].*", "", s))}</a>'
                                  for n, s in enumerate(sommaire, 1))
    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark"><meta name="supported-color-schemes" content="light dark">
<title>{html.escape(titre)}, {html.escape(jour)}</title>
<style>
body {{ margin:0; padding:0; -webkit-text-size-adjust:100%; }}
a.l, p {{ overflow-wrap:anywhere; }}
@media (max-width:640px) {{
  .feuille {{ padding:22px 18px 32px !important; border-radius:0 !important; }}
  .fond {{ padding:0 !important; }}
  h1 {{ font-size:27px !important; line-height:33px !important; }}
}}
@media (prefers-color-scheme:dark) {{
  body, .fond {{ background:#101318 !important; }}
  .feuille {{ background:#181c23 !important; color:#dfe3ea !important; }}
  .t {{ color:#f3f5f8 !important; }}
  .l, .m {{ color:#9dbcf5 !important; }}
  .m, .b {{ border-color:#3a4250 !important; }}
  .g {{ color:#a4adbb !important; }}
}}
</style></head>
<body style="margin:0;padding:0;background:#eceff3;">
<div style="display:none;max-height:0;overflow:hidden;">{apercu}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td class="fond" align="center" style="padding:28px 12px;background:#eceff3;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:680px;"><tr>
<td class="feuille" align="left" style="padding:34px 40px 42px;background:#ffffff;border-radius:8px;color:#2b303a;{POLICE}font-size:16px;line-height:25px;">
<h1 class="t" style="margin:0;font-size:32px;line-height:38px;color:#171a21;">{html.escape(titre)}</h1>
<p class="g" style="margin:4px 0 16px;color:#5b6472;">{html.escape(jour[0].upper() + jour[1:])}</p>
<p style="margin:0;font-size:15px;line-height:26px;">{menu}</p>
{corps}
<p class="g" style="margin:36px 0 0;font-size:14px;line-height:21px;color:#5b6472;">🎓 se lit en entier avec Europresse. Le nombre entre parenthèses est celui des articles du média sur le sujet. Les résumés sont écrits par une IA à partir des titres et extraits, l'article fait foi.</p>
</td></tr></table></td></tr></table></body></html>"""


def leger(md):
    """Sans la liste des articles non retenus, qui fait à elle seule la plus grande partie du poids."""
    return re.split(r"(?m)^## Tout le reste ", md)[0].rstrip()


def en_texte(md):
    """Version lisible sans mise en forme, les adresses après chaque média."""
    return LIEN.sub(r"\1 \2", re.sub(r"(?m)^#+ |\*\*", "", md))


def envoyer(sujet, md, code_html=None):
    """Rend l'identifiant du mail, qui permet de reconnaître un avis de non-remise."""
    a = destinataire()
    m = email.message.EmailMessage(policy=email.policy.SMTP)
    m["From"] = email.utils.formataddr(("Bob", EXPEDITEUR))
    m["To"] = a
    m["Subject"] = sujet
    m["Date"] = email.utils.localtime()
    m["Message-ID"] = email.utils.make_msgid(domain=EXPEDITEUR.split("@")[1])
    if code_html:
        # les adresses sont déjà dans la version HTML, les répéter doublerait le poids
        m.set_content(LIEN.sub(r"\1", re.sub(r"(?m)^#+ |\*\*", "", md)), cte="quoted-printable")
        m.add_alternative(code_html, subtype="html", cte="quoted-printable")
    else:
        m.set_content(en_texte(md), cte="quoted-printable")
    mdp = MOT_DE_PASSE.read_text().rstrip("\n")
    if os.environ.get("BOB_TEST_SMTP"):
        s = smtplib.SMTP("127.0.0.1", int(os.environ["BOB_TEST_SMTP"]), timeout=30)
    else:
        s = smtplib.SMTP_SSL(SERVEUR, 465, timeout=60, context=ssl.create_default_context())
    with s:
        if not os.environ.get("BOB_TEST_SMTP"):
            s.login(EXPEDITEUR, mdp)
        s.send_message(m, EXPEDITEUR, [a])
    return m["Message-ID"], len(m.as_bytes())
