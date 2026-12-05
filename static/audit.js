/* Page d'audit du propriétaire. Le texte passe par textContent. */

document.addEventListener("DOMContentLoaded", function () {
  let audit = lireJson("audit-data");
  let enCours = false;

  function nombre(valeur) {
    return Number(valeur || 0).toLocaleString(document.documentElement.lang);
  }

  function octets(valeur) {
    const n = Number(valeur || 0);
    const unites = [tr("o"), tr("Ko"), tr("Mo"), tr("Go"), tr("To")];
    let reste = n;
    let index = 0;
    while (reste >= 1024 && index < unites.length - 1) {
      reste /= 1024;
      index += 1;
    }
    const texte = index === 0
      ? String(Math.round(reste))
      : reste.toLocaleString(document.documentElement.lang, { maximumFractionDigits: reste >= 10 ? 0 : 1 });
    return texte + " " + unites[index];
  }

  function detailOctets(valeur) {
    return nombre(valeur) + (" " + tr("octets"));
  }

  function dateCourte(iso) {
    if (!iso) return "—";
    const date = new Date(iso);
    if (Number.isNaN(date.getTime())) return iso;
    return date.toLocaleString(document.documentElement.lang);
  }

  function duree(secondes) {
    const total = Math.max(0, Math.floor(Number(secondes) || 0));
    const heures = Math.floor(total / 3600);
    const minutes = Math.floor((total % 3600) / 60);
    if (heures) return heures + " h " + minutes + " min";
    return minutes + " min";
  }

  function pourcent(part, total) {
    if (!total) return "0 %";
    return (part / total * 100).toLocaleString(document.documentElement.lang, { maximumFractionDigits: 1 }) + " %";
  }

  function vider(id) {
    const zone = document.getElementById(id);
    if (zone) zone.replaceChildren();
    return zone;
  }

  function carte(libelle, valeur, detail) {
    const article = document.createElement("article");
    article.className = "stat";
    const fort = document.createElement("strong");
    fort.textContent = valeur;
    const span = document.createElement("span");
    span.textContent = libelle;
    article.append(fort, span);
    if (detail) {
      const petit = document.createElement("small");
      petit.textContent = detail;
      article.append(petit);
    }
    return article;
  }

  function tableau(colonnes, lignes, vide) {
    if (!lignes.length) {
      const paragraphe = document.createElement("p");
      paragraphe.className = "vide";
      paragraphe.textContent = vide;
      return paragraphe;
    }
    const enveloppe = document.createElement("div");
    enveloppe.className = "table-scroll";
    const table = document.createElement("table");
    table.className = "comptes";
    const thead = document.createElement("thead");
    const entete = document.createElement("tr");
    colonnes.forEach(function (colonne) {
      const th = document.createElement("th");
      th.textContent = colonne;
      entete.append(th);
    });
    thead.append(entete);
    const corps = document.createElement("tbody");
    lignes.forEach(function (cellules) {
      const tr = document.createElement("tr");
      cellules.forEach(function (cellule) {
        const td = document.createElement("td");
        if (cellule && cellule.noeud) {
          td.append(cellule.noeud);
        } else {
          td.textContent = cellule == null ? "" : String(cellule);
        }
        tr.append(td);
      });
      corps.append(tr);
    });
    table.append(thead, corps);
    enveloppe.append(table);
    return enveloppe;
  }

  function listeSimple(items, vide) {
    if (!items.length) {
      const paragraphe = document.createElement("p");
      paragraphe.className = "vide";
      paragraphe.textContent = vide;
      return paragraphe;
    }
    const ul = document.createElement("ul");
    items.forEach(function (texte) {
      const li = document.createElement("li");
      li.textContent = texte;
      ul.append(li);
    });
    return ul;
  }

  function cours(fiche) {
    return [fiche.matiere, fiche.classe, fiche.specialite].filter(Boolean).map(tr).join(" · ");
  }

  function peindre() {
    if (!audit) return;
    const site = audit.site || {};
    const stockage = audit.stockage || {};
    const sessions = audit.sessions || {};
    const comptes = audit.comptes || {};
    const activite = audit.activite || {};
    const contenu = audit.contenu || {};
    const securite = audit.securite || {};
    const roles = comptes.par_role || {};

    const etat = document.getElementById("etat-site");
    etat.textContent = tr("Relevé du") + " " + dateCourte(audit.genere_le)
      + " · " + tr("processus démarré depuis") + " " + duree(site.duree_secondes)
      + " · " + tr("session") + " " + nombre(site.session_heures) + " h"
      + " · " + tr("cookie") + " " + (site.cookie_securise ? tr("HTTPS seulement") : tr("aussi en HTTP"));

    const bouton = document.getElementById("bouton-site");
    if (site.suspendu) {
      bouton.textContent = tr("Réactiver le site");
      bouton.className = "bouton";
    } else {
      bouton.textContent = tr("Suspendre le site");
      bouton.className = "bouton bouton-danger";
    }

    let banniere = document.getElementById("banniere-site");
    if (site.suspendu) {
      if (!banniere) {
        banniere = document.createElement("p");
        banniere.id = "banniere-site";
        banniere.className = "banniere";
        document.getElementById("zone-pilotage").prepend(banniere);
      }
      banniere.textContent = tr("Le site est suspendu")
        + (site.par ? (" " + tr("par") + " ") + site.par : "")
        + (site.depuis ? (" " + tr("depuis le") + " ") + dateCourte(site.depuis) : "")
        + ". " + tr("Toi seul peux encore naviguer.");
    } else if (banniere) {
      banniere.remove();
    }

    const zoneSessions = vider("zone-sessions");
    const grilleSessions = document.createElement("div");
    grilleSessions.className = "grille-stats";
    grilleSessions.append(
      carte(tr("En ligne"), nombre(sessions.en_ligne), tr("activité < 15 min")),
      carte(tr("Personnes avec une session"), nombre(sessions.personnes)),
      carte(tr("Sessions ouvertes"), nombre(sessions.ouvertes)),
      carte(tr("Déconnectées, jeton encore en base"), nombre(sessions.deconnectees))
    );
    zoneSessions.append(grilleSessions);
    zoneSessions.append(tableau(
      [tr("Nom"), tr("Identifiant"), tr("Rôle"), tr("État"), tr("Depuis"), tr("Dernière activité"), tr("Expire"), tr("Navigateur")],
      (sessions.liste || []).map(function (session) {
        const etatSession = document.createElement("span");
        if (session.suspendu) {
          etatSession.textContent = tr("Compte suspendu");
        } else if (session.en_ligne) {
          etatSession.className = "badge";
          etatSession.textContent = tr("En ligne");
        } else {
          etatSession.textContent = tr("Session ouverte");
        }
        return [
          session.nom,
          session.username,
          session.role ? libelleRole(session.role) : "—",
          { noeud: etatSession },
          dateCourte(session.depuis),
          dateCourte(session.vu),
          dateCourte(session.expire),
          session.agent || "—"
        ];
      }),
      tr("Personne n'est connecté.")
    ));

    const zoneStockage = vider("zone-stockage");
    zoneStockage.append(
      carte(tr("Fichiers envoyés"), octets(stockage.uploads_octets), detailOctets(stockage.uploads_octets) + " · " + nombre(stockage.uploads_fichiers) + " " + tr("fichiers")),
      carte(tr("Fiches"), nombre(stockage.matiere_fichiers), tr("Fiches enregistrées")),
      carte(tr("Base SQLite"), octets(stockage.base_octets), detailOctets(stockage.base_octets)),
      carte(tr("Dossier des données"), octets(stockage.instance_octets), detailOctets(stockage.instance_octets)),
      carte(tr("Disque utilisé"), pourcent(stockage.disque_utilise_octets, stockage.disque_total_octets), octets(stockage.disque_utilise_octets) + (" " + tr("sur") + " ") + octets(stockage.disque_total_octets)),
      carte(tr("Disque libre"), octets(stockage.disque_libre_octets), detailOctets(stockage.disque_libre_octets)),
      carte(tr("Taille max d'un envoi"), octets(site.envoi_max_octets), detailOctets(site.envoi_max_octets))
    );

    const zoneComptes = vider("zone-comptes");
    zoneComptes.append(
      carte(tr("Comptes"), nombre(comptes.total)),
      carte(tr("Actifs"), nombre(comptes.actifs)),
      carte(tr("Suspendus"), nombre(comptes.suspendus)),
      carte(tr("Élèves"), nombre(roles.user)),
      carte(tr("Modérateurs"), nombre(roles.moderator)),
      carte(tr("Administrateurs"), nombre(roles.admin)),
      carte(tr("Propriétaires"), nombre(roles.owner)),
      carte(tr("Créés en 24 h"), nombre(comptes.crees_24h)),
      carte(tr("Créés en 7 jours"), nombre(comptes.crees_7j)),
      carte(tr("Créés en 30 jours"), nombre(comptes.crees_30j)),
      carte(tr("Ont publié"), nombre(comptes.avec_envois)),
      carte(tr("Ont téléchargé"), nombre(comptes.avec_telechargements)),
      carte(tr("Sans activité"), nombre(comptes.sans_activite))
    );
    const anciennete = document.getElementById("zone-anciennete");
    const ancien = comptes.plus_ancien;
    const recent = comptes.plus_recent;
    anciennete.textContent = ancien
      ? (tr("Plus ancien :") + " ") + ancien.username + " (" + dateCourte(ancien.le) + (tr("). Plus récent :") + " ") + recent.username + " (" + dateCourte(recent.le) + ")."
      : tr("Aucun compte daté.");

    const zoneActivite = vider("zone-activite");
    zoneActivite.append(
      carte(tr("Envois enregistrés"), nombre(activite.envois)),
      carte(tr("Téléchargements enregistrés"), nombre(activite.telechargements)),
      carte(tr("Fiches distinctes téléchargées"), nombre(activite.fiches_telechargees)),
      carte(tr("Envois perdus"), nombre(activite.envois_perdus), tr("cités sur un compte, absents du disque"))
    );
    vider("zone-auteurs").append(tableau(
      [tr("Identifiant"), tr("Fiches")],
      (activite.top_auteurs || []).map(function (ligne) { return [ligne.username, nombre(ligne.nombre)]; }),
      tr("Aucune publication.")
    ));
    const etoiles = audit.etoiles || {};
    const zoneEtoiles = vider("zone-etoiles");
    if (zoneEtoiles) {
      zoneEtoiles.append(
        carte(tr("Étoiles posées"), nombre(etoiles.total)),
        carte(tr("Matières avec une étoile"), nombre((etoiles.par_matiere || []).length))
      );
    }
    const globale = vider("zone-etoile-globale");
    if (globale) {
      if (!etoiles.plus_etoilee) {
        const vide = document.createElement("p");
        vide.className = "vide";
        vide.textContent = tr("Aucune fiche n'a encore d'étoile.");
        globale.append(vide);
      } else {
        const fiche = etoiles.plus_etoilee;
        globale.append(tableau(
          [tr("Titre"), tr("Auteur"), tr("Cours"), tr("Étoiles")],
          [[fiche.titre, fiche.auteur, cours(fiche), nombre(fiche.etoiles)]],
          tr("Aucune fiche n'a encore d'étoile.")
        ));
      }
    }
    const parMatiere = [];
    (etoiles.par_matiere || []).forEach(function (groupe) {
      (groupe.fiches || []).forEach(function (fiche) {
        parMatiere.push([tr(groupe.matiere), fiche.titre, fiche.auteur, cours(fiche), nombre(fiche.etoiles)]);
      });
    });
    const zoneMatieresEtoiles = vider("zone-etoiles-matiere");
    if (zoneMatieresEtoiles) {
      zoneMatieresEtoiles.append(tableau(
        [tr("Matière"), tr("Titre"), tr("Auteur"), tr("Cours"), tr("Étoiles")],
        parMatiere,
        tr("Aucune matière n'a de fiche étoilée.")
      ));
    }

    vider("zone-lecteurs").append(tableau(
      [tr("Identifiant"), tr("Téléchargements")],
      (activite.top_lecteurs || []).map(function (ligne) { return [ligne.username, nombre(ligne.nombre)]; }),
      tr("Aucun téléchargement.")
    ));

    const zoneContenu = vider("zone-contenu");
    zoneContenu.append(
      carte(tr("Fiches valides"), nombre(contenu.fiches)),
      carte(tr("Matières"), nombre(contenu.matieres)),
      carte(tr("Classes"), nombre(contenu.classes)),
      carte(tr("Spécialités"), nombre(contenu.specialites)),
      carte(tr("Cours vides"), nombre(contenu.cours_vides)),
      carte(tr("JSON invalides"), nombre(contenu.json_invalides)),
      carte(tr("Identifiants en double"), nombre(contenu.doublons)),
      carte(tr("Fichiers manquants"), nombre(contenu.fichiers_manquants)),
      carte(tr("Auteurs inconnus"), nombre(contenu.auteurs_inconnus)),
      carte(tr("Taille moyenne"), octets(contenu.taille_moyenne_octets), detailOctets(contenu.taille_moyenne_octets))
    );
    vider("zone-matieres").append(tableau(
      [tr("Matière"), tr("Fiches"), tr("Cours"), tr("Volume")],
      (contenu.par_matiere || []).map(function (ligne) {
        return [tr(ligne.nom), nombre(ligne.fiches), nombre(ligne.cours), octets(ligne.octets)];
      }),
      tr("Aucune fiche.")
    ));
    vider("zone-classes").append(tableau(
      [tr("Classe"), tr("Fiches"), tr("Volume")],
      (contenu.par_classe || []).map(function (ligne) {
        return [tr(ligne.nom), nombre(ligne.fiches), octets(ligne.octets)];
      }),
      tr("Aucune fiche.")
    ));
    vider("zone-extensions").append(tableau(
      [tr("Type"), tr("Fiches"), tr("Volume")],
      (contenu.par_extension || []).map(function (ligne) {
        return [ligne.nom, nombre(ligne.fiches), octets(ligne.octets)];
      }),
      tr("Aucune fiche.")
    ));
    vider("zone-gros").append(tableau(
      [tr("Titre"), tr("Auteur"), tr("Cours"), tr("Taille")],
      (contenu.plus_gros || []).map(function (ligne) {
        return [ligne.titre, ligne.auteur, cours(ligne), octets(ligne.octets)];
      }),
      tr("Aucun fichier.")
    ));
    vider("zone-recentes").append(tableau(
      [tr("Titre"), tr("Auteur"), tr("Cours"), tr("Quand")],
      (contenu.dernieres || []).map(function (ligne) {
        return [ligne.titre, ligne.auteur, cours(ligne), dateCourte(ligne.le)];
      }),
      tr("Aucune fiche.")
    ));
    vider("zone-vides").append(listeSimple(
      (contenu.cours_vides_liste || []).map(function (ligne) {
        return cours(ligne);
      }),
      tr("Aucun cours vide.")
    ));
    if ((contenu.cours_vides || 0) > (contenu.cours_vides_liste || []).length) {
      const suite = document.createElement("p");
      suite.className = "note";
      suite.textContent = (tr("Extrait de") + " ") + (contenu.cours_vides_liste || []).length + (" " + tr("cours vides sur") + " ") + nombre(contenu.cours_vides) + ".";
      document.getElementById("zone-vides").append(suite);
    }
    vider("zone-orphelins").append(tableau(
      [tr("Fichier"), tr("Taille")],
      (contenu.orphelins_liste || []).map(function (ligne) {
        return [ligne.nom, octets(ligne.octets)];
      }),
      tr("Aucun orphelin.")
    ));
    document.getElementById("zone-types").textContent = (tr("Types autorisés à l'envoi :") + " ") + (contenu.types_autorises || []).join(", ");

    const zoneSecurite = vider("zone-securite");
    zoneSecurite.append(
      carte(tr("Identifiants suivis"), nombre(securite.tentatives_suivies), tr("échecs récents de mot de passe")),
      carte(tr("Identifiants bloqués"), nombre((securite.identifiants_bloques || []).length)),
      carte(tr("Comptes suspendus"), nombre((securite.comptes_suspendus || []).length))
    );
    vider("zone-bloques").append(listeSimple(securite.identifiants_bloques || [], tr("Aucun identifiant bloqué.")));
    vider("zone-bannis").append(tableau(
      [tr("Identifiant"), tr("Rôle")],
      (securite.comptes_suspendus || []).map(function (ligne) {
        return [ligne.username, libelleRole(ligne.role)];
      }),
      tr("Aucun compte suspendu.")
    ));
    dessinerGraphiques(site, stockage, comptes, roles, activite, contenu, etoilesDe(audit));
  }

  function etoilesDe(releve) {
    return releve.etoiles || {};
  }

  function dessinerGraphiques(site, stockage, comptes, roles, activite, contenu, etoiles) {
    const zone = document.getElementById("graphiques");
    if (!zone || typeof anneau !== "function") return;
    zone.replaceChildren();
    const rolesParts = [
      { libelle: tr("Élèves"), valeur: roles.user || 0, couleur: "#1d6b4f" },
      { libelle: tr("Modérateurs"), valeur: roles.moderator || 0, couleur: "#1d4e89" },
      { libelle: tr("Administrateurs"), valeur: roles.admin || 0, couleur: "#b86b12" },
      { libelle: tr("Propriétaire"), valeur: roles.owner || 0, couleur: "#6b3fa0" }
    ];
    const blocRoles = document.createElement("div");
    const titreRoles = document.createElement("h3");
    titreRoles.textContent = tr("Comptes");
    blocRoles.append(titreRoles, anneau(rolesParts));
    const blocStock = document.createElement("div");
    const titreStock = document.createElement("h3");
    titreStock.textContent = tr("Disque");
    blocStock.append(
      titreStock,
      barreAnimee(tr("Utilisé"), stockage.disque_utilise_octets || 0, stockage.disque_total_octets || 0, octets(stockage.disque_utilise_octets)),
      barreAnimee(tr("Libre"), stockage.disque_libre_octets || 0, stockage.disque_total_octets || 0, octets(stockage.disque_libre_octets))
    );
    const blocMatiere = document.createElement("div");
    const titreMatiere = document.createElement("h3");
    titreMatiere.textContent = tr("Fiches par matière");
    blocMatiere.append(titreMatiere);
    const matieres = (contenu.par_matiere || []).slice(0, 8);
    const maxFiches = matieres.reduce(function (max, ligne) {
      return Math.max(max, ligne.fiches || 0);
    }, 0);
    matieres.forEach(function (ligne) {
      blocMatiere.append(barreAnimee(tr(ligne.nom), ligne.fiches || 0, maxFiches, nombre(ligne.fiches) + " " + tr("fiches")));
    });
    const blocEtoiles = document.createElement("div");
    const titreEtoiles = document.createElement("h3");
    titreEtoiles.textContent = tr("Étoiles");
    blocEtoiles.append(titreEtoiles);
    if (etoiles.plus_etoilee) {
      const phrase = document.createElement("p");
      phrase.textContent = etoiles.plus_etoilee.titre + " · " + nombre(etoiles.plus_etoilee.etoiles);
      blocEtoiles.append(phrase);
    }
    (etoiles.par_matiere || []).slice(0, 6).forEach(function (groupe) {
      const fiche = (groupe.fiches || [])[0];
      if (!fiche) return;
      blocEtoiles.append(barreAnimee(tr(groupe.matiere), fiche.etoiles || 0, etoiles.plus_etoilee ? etoiles.plus_etoilee.etoiles : fiche.etoiles, fiche.titre));
    });
    zone.append(blocRoles, blocStock, blocMatiere, blocEtoiles);
    if (site.suspendu) {
      const pause = document.createElement("p");
      pause.className = "note";
      pause.textContent = tr("Le site est suspendu.");
      zone.prepend(pause);
    }
  }

  function appliquer(data, message) {
    audit = data;
    peindre();
    if (message) afficherStatut("statut", message, "ok");
  }

  function actualiser(message) {
    if (enCours) return;
    enCours = true;
    api("/owner/audit.json").then(function (reponse) {
      enCours = false;
      if (reponse.status === 401) {
        window.location.assign("/auth/login-page?next=/owner/audit");
        return;
      }
      if (!reponse.ok) {
        afficherStatut("statut", reponse.data.error || tr("Relevé indisponible"), "erreur");
        return;
      }
      appliquer(reponse.data, message);
    });
  }

  document.getElementById("bouton-actualiser").addEventListener("click", function () {
    actualiser(tr("Relevé actualisé."));
  });

  document.getElementById("bouton-site").addEventListener("click", function () {
    if (!audit || enCours) return;
    const suspendre = !audit.site.suspendu;
    const question = suspendre
      ? tr("Suspendre le site ? Les élèves, les modérateurs et les administrateurs n'y auront plus accès.")
      : tr("Réactiver le site pour tout le monde ?");
    if (!window.confirm(question)) return;
    enCours = true;
    const bouton = document.getElementById("bouton-site");
    bouton.disabled = true;
    api("/owner/site", { method: "POST", json: { suspendu: suspendre } }).then(function (reponse) {
      enCours = false;
      bouton.disabled = false;
      if (!reponse.ok) {
        afficherStatut("statut", reponse.data.error || tr("Action impossible"), "erreur");
        return;
      }
      appliquer(reponse.data, suspendre ? tr("Site suspendu.") : tr("Site réactivé."));
    });
  });

  document.querySelectorAll("[data-onglet]").forEach(function (bouton) {
    bouton.addEventListener("click", function () {
      document.querySelectorAll("[data-onglet]").forEach(function (autre) {
        autre.setAttribute("aria-selected", autre === bouton ? "true" : "false");
      });
      document.querySelectorAll(".onglet").forEach(function (panneau) {
        panneau.hidden = panneau.id !== "onglet-" + bouton.dataset.onglet;
      });
    });
  });

  peindre();
  setInterval(function () {
    if (document.hidden) return;
    actualiser("");
  }, 20000);
});

document.addEventListener("DOMContentLoaded", function () {
  const bouton = document.getElementById("bouton-mise-a-jour");
  if (!bouton) return;
  bouton.addEventListener("click", async function () {
    if (!window.confirm(tr("Reconstruire et redémarrer le site depuis GitHub ?"))) return;
    bouton.disabled = true;
    const reponse = await api("/owner/mise-a-jour", { method: "POST" });
    bouton.disabled = false;
    afficherStatut("statut", reponse.data.message || reponse.data.error || tr("Action impossible."), reponse.ok ? "ok" : "erreur");
  });
});
