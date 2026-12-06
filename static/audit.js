/* Render the owner audit. Use textContent for displayed text. */

document.addEventListener("DOMContentLoaded", function () {
  let audit = readJson("audit-data");
  let enCours = false;

  function formatNumber(valeur) {
    return Number(valeur || 0).toLocaleString(document.documentElement.lang);
  }

  function formatBytes(valeur) {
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

  function formatByteDetails(valeur) {
    return formatNumber(valeur) + (" " + tr("octets"));
  }

  function formatShortDate(iso) {
    if (!iso) return "—";
    const date = new Date(iso);
    if (Number.isNaN(date.getTime())) return iso;
    return date.toLocaleString(document.documentElement.lang);
  }

  function formatDuration(secondes) {
    const total = Math.max(0, Math.floor(Number(secondes) || 0));
    const heures = Math.floor(total / 3600);
    const minutes = Math.floor((total % 3600) / 60);
    if (heures) return heures + " h " + minutes + " min";
    return minutes + " min";
  }

  function formatPercent(part, total) {
    if (!total) return "0 %";
    return (part / total * 100).toLocaleString(document.documentElement.lang, { maximumFractionDigits: 1 }) + " %";
  }

  function clearOptions(id) {
    const zone = document.getElementById(id);
    if (zone) zone.replaceChildren();
    return zone;
  }

  function buildMetricCard(libelle, valeur, detail) {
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

  function renderTable(colonnes, lignes, vide) {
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

  function renderList(items, vide) {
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

  function formatCourse(fiche) {
    return [fiche.matiere, fiche.classe, fiche.specialite].filter(Boolean).map(tr).join(" · ");
  }

  function renderSearchResults() {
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
    etat.textContent = tr("Relevé du") + " " + formatShortDate(audit.genere_le)
      + " · " + tr("processus démarré depuis") + " " + formatDuration(site.duree_secondes)
      + " · " + tr("session") + " " + formatNumber(site.session_heures) + " h"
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
        + (site.depuis ? (" " + tr("depuis le") + " ") + formatShortDate(site.depuis) : "")
        + ". " + tr("Toi seul peux encore naviguer.");
    } else if (banniere) {
      banniere.remove();
    }

    const zoneSessions = clearOptions("zone-sessions");
    const grilleSessions = document.createElement("div");
    grilleSessions.className = "grille-stats";
    grilleSessions.append(
      buildMetricCard(tr("En ligne"), formatNumber(sessions.en_ligne), tr("activité < 15 min")),
      buildMetricCard(tr("Personnes avec une session"), formatNumber(sessions.personnes)),
      buildMetricCard(tr("Sessions ouvertes"), formatNumber(sessions.ouvertes)),
      buildMetricCard(tr("Déconnectées, jeton encore en base"), formatNumber(sessions.deconnectees))
    );
    zoneSessions.append(grilleSessions);
    zoneSessions.append(renderTable(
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
          session.role ? roleLabel(session.role) : "—",
          { noeud: etatSession },
          formatShortDate(session.depuis),
          formatShortDate(session.vu),
          formatShortDate(session.expire),
          session.agent || "—"
        ];
      }),
      tr("Personne n'est connecté.")
    ));

    const zoneStockage = clearOptions("zone-stockage");
    zoneStockage.append(
      buildMetricCard(tr("Fichiers envoyés"), formatBytes(stockage.uploads_octets), formatByteDetails(stockage.uploads_octets) + " · " + formatNumber(stockage.uploads_fichiers) + " " + tr("fichiers")),
      buildMetricCard(tr("Fiches"), formatNumber(stockage.matiere_fichiers), tr("Fiches enregistrées")),
      buildMetricCard(tr("Base SQLite"), formatBytes(stockage.base_octets), formatByteDetails(stockage.base_octets)),
      buildMetricCard(tr("Dossier des données"), formatBytes(stockage.instance_octets), formatByteDetails(stockage.instance_octets)),
      buildMetricCard(tr("Disque utilisé"), formatPercent(stockage.disque_utilise_octets, stockage.disque_total_octets), formatBytes(stockage.disque_utilise_octets) + (" " + tr("sur") + " ") + formatBytes(stockage.disque_total_octets)),
      buildMetricCard(tr("Disque libre"), formatBytes(stockage.disque_libre_octets), formatByteDetails(stockage.disque_libre_octets)),
      buildMetricCard(tr("Taille max d'un envoi"), formatBytes(site.envoi_max_octets), formatByteDetails(site.envoi_max_octets))
    );

    const zoneComptes = clearOptions("zone-comptes");
    zoneComptes.append(
      buildMetricCard(tr("Comptes"), formatNumber(comptes.total)),
      buildMetricCard(tr("Actifs"), formatNumber(comptes.actifs)),
      buildMetricCard(tr("Suspendus"), formatNumber(comptes.suspendus)),
      buildMetricCard(tr("Élèves"), formatNumber(roles.user)),
      buildMetricCard(tr("Modérateurs"), formatNumber(roles.moderator)),
      buildMetricCard(tr("Administrateurs"), formatNumber(roles.admin)),
      buildMetricCard(tr("Propriétaires"), formatNumber(roles.owner)),
      buildMetricCard(tr("Créés en 24 h"), formatNumber(comptes.crees_24h)),
      buildMetricCard(tr("Créés en 7 jours"), formatNumber(comptes.crees_7j)),
      buildMetricCard(tr("Créés en 30 jours"), formatNumber(comptes.crees_30j)),
      buildMetricCard(tr("Ont publié"), formatNumber(comptes.avec_envois)),
      buildMetricCard(tr("Ont téléchargé"), formatNumber(comptes.avec_telechargements)),
      buildMetricCard(tr("Sans activité"), formatNumber(comptes.sans_activite))
    );
    const anciennete = document.getElementById("zone-anciennete");
    const ancien = comptes.plus_ancien;
    const recent = comptes.plus_recent;
    anciennete.textContent = ancien
      ? (tr("Plus ancien :") + " ") + ancien.username + " (" + formatShortDate(ancien.le) + (tr("). Plus récent :") + " ") + recent.username + " (" + formatShortDate(recent.le) + ")."
      : tr("Aucun compte daté.");

    const zoneActivite = clearOptions("zone-activite");
    zoneActivite.append(
      buildMetricCard(tr("Envois enregistrés"), formatNumber(activite.envois)),
      buildMetricCard(tr("Téléchargements enregistrés"), formatNumber(activite.telechargements)),
      buildMetricCard(tr("Fiches distinctes téléchargées"), formatNumber(activite.fiches_telechargees)),
      buildMetricCard(tr("Envois perdus"), formatNumber(activite.envois_perdus), tr("cités sur un compte, absents du disque"))
    );
    clearOptions("zone-auteurs").append(renderTable(
      [tr("Identifiant"), tr("Fiches")],
      (activite.top_auteurs || []).map(function (ligne) { return [ligne.username, formatNumber(ligne.nombre)]; }),
      tr("Aucune publication.")
    ));
    const etoiles = audit.etoiles || {};
    const zoneEtoiles = clearOptions("zone-etoiles");
    if (zoneEtoiles) {
      zoneEtoiles.append(
        buildMetricCard(tr("Étoiles posées"), formatNumber(etoiles.total)),
        buildMetricCard(tr("Matières avec une étoile"), formatNumber((etoiles.par_matiere || []).length))
      );
    }
    const globale = clearOptions("zone-etoile-globale");
    if (globale) {
      if (!etoiles.plus_etoilee) {
        const vide = document.createElement("p");
        vide.className = "vide";
        vide.textContent = tr("Aucune fiche n'a encore d'étoile.");
        globale.append(vide);
      } else {
        const fiche = etoiles.plus_etoilee;
        globale.append(renderTable(
          [tr("Titre"), tr("Auteur"), tr("Cours"), tr("Étoiles")],
          [[fiche.titre, fiche.auteur, formatCourse(fiche), formatNumber(fiche.etoiles)]],
          tr("Aucune fiche n'a encore d'étoile.")
        ));
      }
    }
    const parMatiere = [];
    (etoiles.par_matiere || []).forEach(function (groupe) {
      (groupe.fiches || []).forEach(function (fiche) {
        parMatiere.push([tr(groupe.matiere), fiche.titre, fiche.auteur, formatCourse(fiche), formatNumber(fiche.etoiles)]);
      });
    });
    const zoneMatieresEtoiles = clearOptions("zone-etoiles-matiere");
    if (zoneMatieresEtoiles) {
      zoneMatieresEtoiles.append(renderTable(
        [tr("Matière"), tr("Titre"), tr("Auteur"), tr("Cours"), tr("Étoiles")],
        parMatiere,
        tr("Aucune matière n'a de fiche étoilée.")
      ));
    }

    clearOptions("zone-lecteurs").append(renderTable(
      [tr("Identifiant"), tr("Téléchargements")],
      (activite.top_lecteurs || []).map(function (ligne) { return [ligne.username, formatNumber(ligne.nombre)]; }),
      tr("Aucun téléchargement.")
    ));

    const zoneContenu = clearOptions("zone-contenu");
    zoneContenu.append(
      buildMetricCard(tr("Fiches valides"), formatNumber(contenu.fiches)),
      buildMetricCard(tr("Matières"), formatNumber(contenu.matieres)),
      buildMetricCard(tr("Classes"), formatNumber(contenu.classes)),
      buildMetricCard(tr("Spécialités"), formatNumber(contenu.specialites)),
      buildMetricCard(tr("Cours vides"), formatNumber(contenu.cours_vides)),
      buildMetricCard(tr("JSON invalides"), formatNumber(contenu.json_invalides)),
      buildMetricCard(tr("Identifiants en double"), formatNumber(contenu.doublons)),
      buildMetricCard(tr("Fichiers manquants"), formatNumber(contenu.fichiers_manquants)),
      buildMetricCard(tr("Auteurs inconnus"), formatNumber(contenu.auteurs_inconnus)),
      buildMetricCard(tr("Taille moyenne"), formatBytes(contenu.taille_moyenne_octets), formatByteDetails(contenu.taille_moyenne_octets))
    );
    clearOptions("zone-matieres").append(renderTable(
      [tr("Matière"), tr("Fiches"), tr("Cours"), tr("Volume")],
      (contenu.par_matiere || []).map(function (ligne) {
        return [tr(ligne.nom), formatNumber(ligne.fiches), formatNumber(ligne.cours), formatBytes(ligne.octets)];
      }),
      tr("Aucune fiche.")
    ));
    clearOptions("zone-classes").append(renderTable(
      [tr("Classe"), tr("Fiches"), tr("Volume")],
      (contenu.par_classe || []).map(function (ligne) {
        return [tr(ligne.nom), formatNumber(ligne.fiches), formatBytes(ligne.octets)];
      }),
      tr("Aucune fiche.")
    ));
    clearOptions("zone-extensions").append(renderTable(
      [tr("Type"), tr("Fiches"), tr("Volume")],
      (contenu.par_extension || []).map(function (ligne) {
        return [ligne.nom, formatNumber(ligne.fiches), formatBytes(ligne.octets)];
      }),
      tr("Aucune fiche.")
    ));
    clearOptions("zone-gros").append(renderTable(
      [tr("Titre"), tr("Auteur"), tr("Cours"), tr("Taille")],
      (contenu.plus_gros || []).map(function (ligne) {
        return [ligne.titre, ligne.auteur, formatCourse(ligne), formatBytes(ligne.octets)];
      }),
      tr("Aucun fichier.")
    ));
    clearOptions("zone-recentes").append(renderTable(
      [tr("Titre"), tr("Auteur"), tr("Cours"), tr("Quand")],
      (contenu.dernieres || []).map(function (ligne) {
        return [ligne.titre, ligne.auteur, formatCourse(ligne), formatShortDate(ligne.le)];
      }),
      tr("Aucune fiche.")
    ));
    clearOptions("zone-vides").append(renderList(
      (contenu.cours_vides_liste || []).map(function (ligne) {
        return formatCourse(ligne);
      }),
      tr("Aucun cours vide.")
    ));
    if ((contenu.cours_vides || 0) > (contenu.cours_vides_liste || []).length) {
      const suite = document.createElement("p");
      suite.className = "note";
      suite.textContent = (tr("Extrait de") + " ") + (contenu.cours_vides_liste || []).length + (" " + tr("cours vides sur") + " ") + formatNumber(contenu.cours_vides) + ".";
      document.getElementById("zone-vides").append(suite);
    }
    clearOptions("zone-orphelins").append(renderTable(
      [tr("Fichier"), tr("Taille")],
      (contenu.orphelins_liste || []).map(function (ligne) {
        return [ligne.nom, formatBytes(ligne.octets)];
      }),
      tr("Aucun orphelin.")
    ));
    document.getElementById("zone-types").textContent = (tr("Types autorisés à l'envoi :") + " ") + (contenu.types_autorises || []).join(", ");

    const zoneSecurite = clearOptions("zone-securite");
    zoneSecurite.append(
      buildMetricCard(tr("Identifiants suivis"), formatNumber(securite.tentatives_suivies), tr("échecs récents de mot de passe")),
      buildMetricCard(tr("Identifiants bloqués"), formatNumber((securite.identifiants_bloques || []).length)),
      buildMetricCard(tr("Comptes suspendus"), formatNumber((securite.comptes_suspendus || []).length))
    );
    clearOptions("zone-bloques").append(renderList(securite.identifiants_bloques || [], tr("Aucun identifiant bloqué.")));
    clearOptions("zone-bannis").append(renderTable(
      [tr("Identifiant"), tr("Rôle")],
      (securite.comptes_suspendus || []).map(function (ligne) {
        return [ligne.username, roleLabel(ligne.role)];
      }),
      tr("Aucun compte suspendu.")
    ));
    renderCharts(site, stockage, comptes, roles, activite, contenu, starCount(audit));
  }

  function starCount(releve) {
    return releve.etoiles || {};
  }

  function renderCharts(site, stockage, comptes, roles, activite, contenu, etoiles) {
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
    blocRoles.append(titreRoles, renderRingChart(rolesParts));
    const blocStock = document.createElement("div");
    const titreStock = document.createElement("h3");
    titreStock.textContent = tr("Disque");
    blocStock.append(
      titreStock,
      renderBarChart(tr("Utilisé"), stockage.disque_utilise_octets || 0, stockage.disque_total_octets || 0, formatBytes(stockage.disque_utilise_octets)),
      renderBarChart(tr("Libre"), stockage.disque_libre_octets || 0, stockage.disque_total_octets || 0, formatBytes(stockage.disque_libre_octets))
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
      blocMatiere.append(renderBarChart(tr(ligne.nom), ligne.fiches || 0, maxFiches, formatNumber(ligne.fiches) + " " + tr("fiches")));
    });
    const blocEtoiles = document.createElement("div");
    const titreEtoiles = document.createElement("h3");
    titreEtoiles.textContent = tr("Étoiles");
    blocEtoiles.append(titreEtoiles);
    if (etoiles.plus_etoilee) {
      const phrase = document.createElement("p");
      phrase.textContent = etoiles.plus_etoilee.titre + " · " + formatNumber(etoiles.plus_etoilee.etoiles);
      blocEtoiles.append(phrase);
    }
    (etoiles.par_matiere || []).slice(0, 6).forEach(function (groupe) {
      const fiche = (groupe.fiches || [])[0];
      if (!fiche) return;
      blocEtoiles.append(renderBarChart(tr(groupe.matiere), fiche.etoiles || 0, etoiles.plus_etoilee ? etoiles.plus_etoilee.etoiles : fiche.etoiles, fiche.titre));
    });
    zone.append(blocRoles, blocStock, blocMatiere, blocEtoiles);
    if (site.suspendu) {
      const pause = document.createElement("p");
      pause.className = "note";
      pause.textContent = tr("Le site est suspendu.");
      zone.prepend(pause);
    }
  }

  function applyTheme(data, message) {
    audit = data;
    renderSearchResults();
    if (message) showStatus("statut", message, "ok");
  }

  function refreshAudit(message) {
    if (enCours) return;
    enCours = true;
    api("/owner/audit.json").then(function (reponse) {
      enCours = false;
      if (reponse.status === 401) {
        window.location.assign("/auth/login-page?next=/owner/audit");
        return;
      }
      if (!reponse.ok) {
        showStatus("statut", reponse.data.error || tr("Relevé indisponible"), "erreur");
        return;
      }
      applyTheme(reponse.data, message);
    });
  }

  document.getElementById("bouton-actualiser").addEventListener("click", function () {
    refreshAudit(tr("Relevé actualisé."));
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
        showStatus("statut", reponse.data.error || tr("Action impossible"), "erreur");
        return;
      }
      applyTheme(reponse.data, suspendre ? tr("Site suspendu.") : tr("Site réactivé."));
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

  renderSearchResults();
  setInterval(function () {
    if (document.hidden) return;
    refreshAudit("");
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
    showStatus("statut", reponse.data.message || reponse.data.error || tr("Action impossible."), reponse.ok ? "ok" : "erreur");
  });
});
