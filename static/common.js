const catalogueInterface = readJson("catalogue-interface") || {};

function tr(texte) {
  return typeof texte === "string" && Object.hasOwn(catalogueInterface, texte) ? catalogueInterface[texte] : texte;
}

/* Shared page helpers. The session cookie is HttpOnly. Only the separate CSRF cookie is read for write requests. */

function readCookie(nom) {
  const morceaux = document.cookie.split(";");
  for (let i = 0; i < morceaux.length; i += 1) {
    const partie = morceaux[i].trim();
    const egal = partie.indexOf("=");
    if (egal > 0 && partie.slice(0, egal) === nom) {
      return decodeURIComponent(partie.slice(egal + 1));
    }
  }
  return "";
}

function api(chemin, options) {
  options = options || {};
  const methode = options.method || "GET";
  const entetes = { Accept: "application/json" };
  if (methode !== "GET" && methode !== "HEAD") {
    const jeton = readCookie("csrf_access_token");
    if (jeton) entetes["X-CSRF-TOKEN"] = jeton;
  }
  let corps;
  if (options.json !== undefined) {
    entetes["Content-Type"] = "application/json";
    corps = JSON.stringify(options.json);
  } else if (options.body) {
    corps = options.body;
  }

  return fetch(chemin, {
    method: methode,
    credentials: "same-origin",
    headers: entetes,
    body: corps
  }).then(function (reponse) {
    return reponse.text().then(function (texte) {
      let data = {};
      if (texte) {
        try {
          data = JSON.parse(texte);
        } catch (e) {
          data = {
            error: reponse.status === 413
              ? tr("Fichier trop volumineux.")
              : tr("Réponse inattendue du serveur.")
          };
        }
      }
      if (data && typeof data === "object") {
        if (typeof data.error === "string") data.error = tr(data.error);
        if (typeof data.message === "string") data.message = tr(data.message);
      }
      return { ok: reponse.ok, status: reponse.status, data: data };
    });
  }).catch(function () {
    return { ok: false, status: 0, data: { error: tr("Impossible de joindre le serveur.") } };
  });
}

function showStatus(id, message, type) {
  const zone = document.getElementById(id);
  if (!zone) return;
  zone.textContent = message || "";
  zone.classList.remove("ok", "erreur");
  if (type) zone.classList.add(type);
}

function workspaceUrl(role) {
  if (role === "owner") return "/owner/audit";
  if (role === "admin") return "/admin/dashboard";
  if (role === "moderator") return "/moderator/dashboard";
  return "/users/dashboard";
}

function safeDestination(role, chemin) {
  if (!chemin || chemin === "/accueil" || chemin === "/auth/login-page") return workspaceUrl(role);
  if (chemin.indexOf("/owner") === 0 && role !== "owner") return workspaceUrl(role);
  if (chemin.indexOf("/admin") === 0 && role !== "admin" && role !== "owner") return workspaceUrl(role);
  if (chemin.indexOf("/moderator") === 0 && role !== "moderator" && role !== "admin" && role !== "owner") {
    return workspaceUrl(role);
  }
  if (chemin.indexOf("/users") === 0 && role !== "user" && role !== "moderator" && role !== "admin" && role !== "owner") {
    return workspaceUrl(role);
  }
  return chemin;
}

function roleLabel(role) {
  if (role === "owner") return tr("Propriétaire");
  if (role === "admin") return tr("Administrateur");
  if (role === "moderator") return tr("Modérateur");
  return tr("Élève");
}

function readJson(id) {
  const zone = document.getElementById(id);
  if (!zone) return null;
  try {
    return JSON.parse(zone.textContent);
  } catch (e) {
    return null;
  }
}

function audienceLabel(audience) {
  if (audience === "auteur") return tr("Pour tous les utilisateurs");
  if (audience === "equipe") return tr("Pour l'équipe");
  if (audience === "les_deux") return tr("Pour les utilisateurs et l'équipe");
  return "";
}

function commentStatusLabel(commentaire) {
  if (commentaire.statut === "valide") {
    return tr("Validé") + (commentaire.responsable ? (" " + tr("par") + " ") + commentaire.responsable : "");
  }
  if (commentaire.statut === "pris") {
    return tr("Pris en charge par") + " " + (commentaire.responsable || tr("un responsable"));
  }
  return tr("En attente");
}

function showInlineStatus(zone, texte, type) {
  let paragraphe = zone.querySelector(".statut-local");
  if (!paragraphe) {
    paragraphe = document.createElement("p");
    paragraphe.className = "statut statut-local";
    paragraphe.setAttribute("role", "status");
    zone.prepend(paragraphe);
  }
  paragraphe.textContent = texte || "";
  paragraphe.classList.remove("ok", "erreur");
  if (type) paragraphe.classList.add(type);
}

function goToLogin() {
  const retour = window.location.pathname + window.location.search;
  window.location.assign("/auth/login-page?next=" + encodeURIComponent(retour));
}

function buildStarButton(fiche) {
  const bouton = document.createElement("button");
  bouton.type = "button";
  bouton.className = "bouton bouton-secondaire etoile";

  function formatLabel(nombre, actif) {
    const compte = Number(nombre) || 0;
    bouton.textContent = (actif ? "★ " : "☆ ") + compte;
    bouton.setAttribute("aria-pressed", actif ? "true" : "false");
    const action = tr(actif ? "Retirer mon étoile" : "Mettre une étoile");
    bouton.setAttribute("aria-label", action + " · " + tr("Étoiles") + ": " + compte);
  }

  formatLabel(fiche.etoiles, fiche.etoile_moi);
  bouton.addEventListener("click", function () {
    bouton.disabled = true;
    api("/fiches/" + encodeURIComponent(fiche.id) + "/etoile", { method: "POST" }).then(function (reponse) {
      bouton.disabled = false;
      if (reponse.status === 401) {
        goToLogin();
        return;
      }
      if (!reponse.ok) {
        showStatus("statut", reponse.data.error || tr("Étoile impossible"), "erreur");
        return;
      }
      formatLabel(reponse.data.etoiles, reponse.data.etoile);
    });
  });
  return bouton;
}

function renderComments(fiche, panneau) {
  panneau.replaceChildren();
  const attente = document.createElement("p");
  attente.className = "vide";
  attente.textContent = tr("Chargement des commentaires…");
  panneau.append(attente);

  api("/fiches/" + encodeURIComponent(fiche.id) + "/commentaires").then(function (reponse) {
    panneau.replaceChildren();
    if (reponse.status === 401) {
      const lien = document.createElement("a");
      lien.href = "/auth/login-page?next=" + encodeURIComponent(window.location.pathname + window.location.search);
      lien.textContent = tr("Connecte-toi pour lire et écrire un commentaire.");
      panneau.append(lien);
      return;
    }
    if (!reponse.ok) {
      showInlineStatus(panneau, reponse.data.error || tr("Commentaires indisponibles"), "erreur");
      return;
    }

    const form = document.createElement("form");
    const texte = document.createElement("textarea");
    texte.name = "texte";
    texte.required = true;
    texte.maxLength = 2000;
    texte.rows = 3;
    texte.placeholder = tr("Un retour pour améliorer la fiche");
    texte.setAttribute("aria-label", tr("Commentaire"));
    const audience = document.createElement("select");
    audience.setAttribute("aria-label", tr("Qui peut lire ce commentaire"));
    [
      ["auteur", tr("Pour tous les utilisateurs")],
      ["equipe", tr("Seulement pour l'équipe (modération, admin, propriétaire)")],
      ["les_deux", tr("Pour les utilisateurs et l'équipe")]
    ].forEach(function (paire) {
      const option = document.createElement("option");
      option.value = paire[0];
      option.textContent = paire[1];
      audience.append(option);
    });
    const envoyer = document.createElement("button");
    envoyer.type = "submit";
    envoyer.className = "bouton";
    envoyer.textContent = tr("Publier le commentaire");
    const note = document.createElement("p");
    note.className = "note";
    note.textContent = tr("N'importe quel compte peut commenter une fiche. L'équipe ne voit pas un commentaire réservé aux utilisateurs. Une seule personne le suit, puis peut le retirer après avoir modifié la fiche.");
    form.append(texte, audience, note, envoyer);
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      envoyer.disabled = true;
      api("/fiches/" + encodeURIComponent(fiche.id) + "/commentaires", {
        method: "POST",
        json: { texte: texte.value, audience: audience.value }
      }).then(function (creation) {
        envoyer.disabled = false;
        if (creation.status === 401) {
          goToLogin();
          return;
        }
        if (!creation.ok) {
          showInlineStatus(panneau, creation.data.error || tr("Commentaire refusé"), "erreur");
          return;
        }
        texte.value = "";
        renderComments(fiche, panneau);
      });
    });
    panneau.append(form);

    const liste = reponse.data.commentaires || [];
    if (!liste.length) {
      const vide = document.createElement("p");
      vide.className = "vide";
      vide.textContent = tr("Aucun commentaire visible pour toi.");
      panneau.append(vide);
      return;
    }
    liste.forEach(function (commentaire) {
      const article = document.createElement("article");
      article.className = "commentaire";
      const titre = document.createElement("p");
      titre.className = "meta";
      titre.textContent = (commentaire.auteur || tr("Compte")) + " · " + audienceLabel(commentaire.audience) + " · " + commentStatusLabel(commentaire);
      const corps = document.createElement("p");
      corps.textContent = commentaire.texte || "";
      article.append(titre, corps);
      if (commentaire.peut_prendre) {
        const prendre = document.createElement("button");
        prendre.type = "button";
        prendre.className = "bouton bouton-secondaire";
        prendre.textContent = tr("Je m'en occupe");
        prendre.addEventListener("click", function () {
          prendre.disabled = true;
          api("/fiches/" + encodeURIComponent(fiche.id) + "/commentaires/" + encodeURIComponent(commentaire.id) + "/prendre", {
            method: "POST"
          }).then(function (suite) {
            if (!suite.ok) {
              prendre.disabled = false;
              showInlineStatus(panneau, suite.data.error || tr("Prise en charge impossible"), "erreur");
              return;
            }
            renderComments(fiche, panneau);
          });
        });
        article.append(prendre);
      }
      if (commentaire.suivi && !commentaire.peut_retirer) {
        const aide = document.createElement("p");
        aide.className = "note";
        aide.textContent = tr("Tu suis ce commentaire. Enregistre une modification de la fiche pour pouvoir le retirer.");
        article.append(aide);
      }
      if (commentaire.peut_retirer) {
        const retirer = document.createElement("button");
        retirer.type = "button";
        retirer.className = "bouton bouton-danger";
        retirer.textContent = tr("Retirer le commentaire");
        retirer.addEventListener("click", function () {
          if (!window.confirm(tr("Retirer ce commentaire ? La fiche a été modifiée pendant ce suivi."))) return;
          retirer.disabled = true;
          api("/fiches/" + encodeURIComponent(fiche.id) + "/commentaires/" + encodeURIComponent(commentaire.id), {
            method: "DELETE"
          }).then(function (suite) {
            if (!suite.ok) {
              retirer.disabled = false;
              showInlineStatus(panneau, suite.data.error || tr("Retrait impossible"), "erreur");
              return;
            }
            renderComments(fiche, panneau);
          });
        });
        article.append(retirer);
      }
      if (commentaire.peut_valider) {
        const valider = document.createElement("button");
        valider.type = "button";
        valider.className = "bouton";
        valider.textContent = tr("Valider le commentaire");
        valider.addEventListener("click", function () {
          valider.disabled = true;
          api("/fiches/" + encodeURIComponent(fiche.id) + "/commentaires/" + encodeURIComponent(commentaire.id) + "/valider", {
            method: "POST"
          }).then(function (suite) {
            if (!suite.ok) {
              valider.disabled = false;
              showInlineStatus(panneau, suite.data.error || tr("Validation impossible"), "erreur");
              return;
            }
            renderComments(fiche, panneau);
          });
        });
        article.append(valider);
      }
      panneau.append(article);
    });
  });
}

function buildCommentsPanel(fiche) {
  const bloc = document.createElement("div");
  bloc.className = "commentaires";
  const ouvrir = document.createElement("button");
  ouvrir.type = "button";
  ouvrir.className = "bouton bouton-secondaire";
  ouvrir.textContent = tr("Commentaires");
  const panneau = document.createElement("div");
  panneau.hidden = true;
  ouvrir.addEventListener("click", function () {
    panneau.hidden = !panneau.hidden;
    ouvrir.setAttribute("aria-expanded", panneau.hidden ? "false" : "true");
    if (!panneau.hidden) renderComments(fiche, panneau);
  });
  ouvrir.setAttribute("aria-expanded", "false");
  bloc.append(panneau);
  return { bloc: bloc, ouvrir: ouvrir };
}

/* Render a sheet card with textContent for user text. */
function buildSheetCard(sheet, actions = []) {
  const card = document.createElement("article");
  card.className = "fiche";
  const layout = document.createElement("div");
  layout.className = "sheet-layout";
  const content = document.createElement("div");
  content.className = "sheet-content";

  const course = document.createElement("p");
  course.className = "sheet-course";
  course.textContent = [sheet.matiere, sheet.classe, sheet.specialite].filter(Boolean).map(tr).join(" · ");

  const title = document.createElement("h3");
  title.textContent = sheet.title || tr("Sans titre");
  content.append(title);
  if (course.textContent) content.append(course);

  if (sheet.desc) {
    const description = document.createElement("p");
    description.className = "sheet-description";
    description.textContent = sheet.desc;
    content.append(description);
  }

  const metadata = document.createElement("p");
  metadata.className = "sheet-metadata";
  if (sheet.author) {
    const author = document.createElement("span");
    author.textContent = tr("Auteur") + ": " + sheet.author;
    metadata.append(author);
  }
  if (sheet.original_filename) {
    const file = document.createElement("span");
    file.textContent = tr("Fichier") + ": " + sheet.original_filename;
    metadata.append(file);
  }
  if (metadata.childElementCount) content.append(metadata);

  layout.append(content);
  card.append(layout);
  if (!sheet.id) return card;

  const controls = document.createElement("div");
  controls.className = "sheet-controls";
  const download = document.createElement("a");
  download.className = "bouton";
  download.textContent = tr("Télécharger");
  download.href = "/download/"
    + [sheet.matiere, sheet.classe, sheet.specialite, sheet.id].map(encodeURIComponent).join("/");
  const comments = buildCommentsPanel(sheet);

  const primaryActions = document.createElement("div");
  primaryActions.className = "sheet-actions";
  primaryActions.append(buildStarButton(sheet), download);

  const secondaryActions = document.createElement("div");
  secondaryActions.className = "sheet-actions sheet-actions-secondary";
  const report = document.createElement("a");
  report.className = "sheet-report";
  report.href = "/communaute/signaler?sheet_id=" + encodeURIComponent(sheet.id);
  report.textContent = tr("Signaler la fiche");
  secondaryActions.append(comments.ouvrir, report);

  for (const action of actions) {
    const control = document.createElement(action.href ? "a" : "button");
    control.className = "bouton " + (action.classe || "bouton-secondaire");
    control.textContent = action.libelle;
    if (action.href) {
      control.href = action.href;
    } else {
      control.type = "button";
      control.addEventListener("click", action.onClick);
    }
    secondaryActions.append(control);
  }

  controls.append(primaryActions, secondaryActions);
  layout.append(controls);
  card.append(comments.bloc);
  return card;
}

function deleteSheet(url) {
  if (!window.confirm(tr("Supprimer cette fiche ? Cette action est définitive."))) return;
  api(url, { method: "DELETE" }).then(function (reponse) {
    if (!reponse.ok) {
      showStatus("statut", reponse.data.error || tr("Suppression impossible"), "erreur");
      return;
    }
    /* Reload so a deleted document cannot leave a stale download link on screen. */
    sessionStorage.setItem("flash", tr("Fiche supprimée."));
    window.location.reload();
  });
}

/* Filter sheets as the user types or changes a control. */
function mountSheetSearch(formulaire, zone, actionsPour) {
  if (!formulaire || !zone) return;
  const fichesCours = document.getElementById("fichiers");
  const titre = document.getElementById("titre-resultats");
  let delai = 0;
  let serie = 0;

  function searchCriteria() {
    const params = new URLSearchParams();
    new FormData(formulaire).forEach(function (valeur, cle) {
      const texte = String(valeur || "").trim();
      if (!texte || (cle === "etoiles_min" && texte === "0")) return;
      params.set(cle, texte);
    });
    return params;
  }

  function renderSearchResults(reponse) {
    zone.replaceChildren();
    if (!reponse.ok) {
      showStatus("statut", reponse.data.error || tr("Recherche impossible"), "erreur");
      return;
    }
    showStatus("statut", "", "");
    const liste = reponse.data.fiches || [];
    if (!liste.length) {
      const vide = document.createElement("p");
      vide.className = "vide";
      vide.textContent = tr("Aucune fiche ne correspond.");
      zone.append(vide);
      return;
    }
    liste.forEach(function (fiche) {
      if (!fiche || !fiche.id) return;
      zone.append(buildSheetCard(fiche, actionsPour ? actionsPour(fiche) : []));
    });
    if (reponse.data.tronque) {
      const suite = document.createElement("p");
      suite.className = "note";
      suite.textContent = tr("Seules les 80 premières fiches sont affichées. Affine la recherche.");
      zone.append(suite);
    }
  }

  function runSearch() {
    const params = searchCriteria();
    const ticket = ++serie;
    const rechercheActive = Boolean(params.toString());
    zone.hidden = !rechercheActive;
    if (fichesCours) fichesCours.hidden = rechercheActive;
    if (titre) {
      titre.textContent = rechercheActive
        ? tr("Résultats de la recherche")
        : fichesCours?.dataset.defaultTitle || tr("Fiches disponibles");
    }
    if (!rechercheActive) {
      zone.replaceChildren();
      zone.removeAttribute("aria-busy");
      showStatus("statut", "", "");
      return;
    }
    zone.textContent = tr("Recherche en cours…");
    zone.setAttribute("aria-busy", "true");
    api("/info/recherche?" + params.toString()).then(function (reponse) {
      if (ticket !== serie) return;
      zone.removeAttribute("aria-busy");
      renderSearchResults(reponse);
    });
  }

  function scheduleSearch() {
    window.clearTimeout(delai);
    delai = window.setTimeout(runSearch, 250);
  }

  formulaire.addEventListener("submit", function (event) {
    event.preventDefault();
    window.clearTimeout(delai);
    runSearch();
  });
  formulaire.addEventListener("reset", function () {
    window.clearTimeout(delai);
    delai = window.setTimeout(runSearch, 0);
  });
  formulaire.querySelectorAll("input").forEach(function (champ) {
    champ.addEventListener("input", scheduleSearch);
    champ.addEventListener("search", function () {
      window.clearTimeout(delai);
      runSearch();
    });
  });
  formulaire.querySelectorAll("select").forEach(function (champ) {
    champ.addEventListener("change", function () {
      window.clearTimeout(delai);
      runSearch();
    });
  });
}

/* Load subjects, classes, and specializations from the existing catalog endpoints. */
function mountCourseSelector(racine, options) {
  options = options || {};
  const etat = { matiere: "", classe: "", specialite: "" };
  let valeurs = options.valeurs || null;
  if (!valeurs) {
    try {
      valeurs = JSON.parse(sessionStorage.getItem("fiche-cours") || "null");
    } catch (e) {
      valeurs = null;
    }
  }

  function createSelect(etiquette) {
    const bloc = document.createElement("label");
    bloc.className = "champ";
    const span = document.createElement("span");
    span.textContent = etiquette;
    const select = document.createElement("select");
    bloc.append(span, select);
    racine.append(bloc);
    return select;
  }

  function clearOptions(select, libelle) {
    select.replaceChildren();
    const option = document.createElement("option");
    option.value = "";
    option.textContent = libelle;
    select.append(option);
  }

  function fillOptions(select, noms, libelle) {
    clearOptions(select, libelle);
    (noms || []).forEach(function (nom) {
      const option = document.createElement("option");
      option.value = nom;
      option.textContent = tr(nom);
      select.append(option);
    });
  }

  const selectMatiere = createSelect(tr("Matière"));
  const selectClasse = createSelect(tr("Classe"));
  const selectSpecialite = createSelect(tr("Spécialité"));
  selectClasse.disabled = true;
  selectSpecialite.disabled = true;

  function onlyAvailableOption(select) {
    /* Automatically select the only available option without counting the placeholder. */
    let seule = "";
    let nombre = 0;
    for (let i = 0; i < select.options.length; i += 1) {
      const valeur = select.options[i].value;
      if (!valeur) continue;
      nombre += 1;
      seule = valeur;
    }
    return nombre === 1 ? seule : "";
  }

  function completeCourse() {
    if (!etat.matiere || !etat.classe || !etat.specialite) return null;
    return { matiere: etat.matiere, classe: etat.classe, specialite: etat.specialite };
  }

  function notifySelection() {
    const choix = completeCourse();
    if (choix) sessionStorage.setItem("fiche-cours", JSON.stringify(choix));
    if (options.onChange) options.onChange(choix);
  }

  function loadSpecializations() {
    clearOptions(selectSpecialite, tr("Choisir une spécialité"));
    selectSpecialite.disabled = true;
    etat.specialite = "";
    if (!etat.classe) {
      notifySelection();
      return Promise.resolve();
    }
    const url = "/info/specialite/"
      + encodeURIComponent(etat.matiere) + "/"
      + encodeURIComponent(etat.classe);
    return api(url).then(function (reponse) {
      if (!reponse.ok) {
        showStatus("statut", reponse.data.error || tr("Spécialités indisponibles"), "erreur");
        notifySelection();
        return;
      }
      fillOptions(selectSpecialite, reponse.data.specialite, tr("Choisir une spécialité"));
      selectSpecialite.disabled = false;
      if (valeurs && valeurs.specialite) {
        selectSpecialite.value = valeurs.specialite;
        if (selectSpecialite.value) etat.specialite = valeurs.specialite;
        valeurs = null;
      }
      if (!etat.specialite) {
        const seule = onlyAvailableOption(selectSpecialite);
        if (seule) {
          selectSpecialite.value = seule;
          etat.specialite = seule;
        }
      }
      notifySelection();
    });
  }

  function loadGrades() {
    clearOptions(selectClasse, tr("Choisir une classe"));
    clearOptions(selectSpecialite, tr("Choisir une spécialité"));
    selectClasse.disabled = true;
    selectSpecialite.disabled = true;
    etat.classe = "";
    etat.specialite = "";
    if (!etat.matiere) {
      notifySelection();
      return Promise.resolve();
    }
    return api("/info/classe/" + encodeURIComponent(etat.matiere)).then(function (reponse) {
      if (!reponse.ok) {
        showStatus("statut", reponse.data.error || tr("Classes indisponibles"), "erreur");
        notifySelection();
        return;
      }
      fillOptions(selectClasse, reponse.data.classe, tr("Choisir une classe"));
      selectClasse.disabled = false;
      if (valeurs && valeurs.classe) {
        selectClasse.value = valeurs.classe;
        if (selectClasse.value) {
          etat.classe = valeurs.classe;
          return loadSpecializations();
        }
        valeurs = null;
      }
      const seuleClasse = onlyAvailableOption(selectClasse);
      if (seuleClasse) {
        selectClasse.value = seuleClasse;
        etat.classe = seuleClasse;
        return loadSpecializations();
      }
      notifySelection();
    });
  }

  selectMatiere.addEventListener("change", function () {
    etat.matiere = selectMatiere.value;
    valeurs = null;
    loadGrades();
  });
  selectClasse.addEventListener("change", function () {
    etat.classe = selectClasse.value;
    valeurs = null;
    loadSpecializations();
  });
  selectSpecialite.addEventListener("change", function () {
    etat.specialite = selectSpecialite.value;
    notifySelection();
  });

  return {
    lire: completeCourse,
    demarrer: function () {
      clearOptions(selectMatiere, tr("Choisir une matière"));
      clearOptions(selectClasse, tr("Choisir une classe"));
      clearOptions(selectSpecialite, tr("Choisir une spécialité"));
      return api("/info/matiere").then(function (reponse) {
        if (!reponse.ok) {
          showStatus("statut", reponse.data.error || tr("Matières indisponibles"), "erreur");
          return;
        }
        fillOptions(selectMatiere, reponse.data.matiere, tr("Choisir une matière"));
        if (valeurs && valeurs.matiere) {
          selectMatiere.value = valeurs.matiere;
          if (selectMatiere.value) {
            etat.matiere = valeurs.matiere;
            return loadGrades();
          }
          valeurs = null;
        }
        const seuleMatiere = onlyAvailableOption(selectMatiere);
        if (seuleMatiere) {
          selectMatiere.value = seuleMatiere;
          etat.matiere = seuleMatiere;
          return loadGrades();
        }
      });
    }
  };
}

function renderNavigation() {
  const zone = document.getElementById("nav-compte");
  if (!zone) return;
  api("/auth/me").then(function (reponse) {
    zone.replaceChildren();
    const compte = reponse.ok ? reponse.data : null;
    document.body.dataset.connecte = compte ? "1" : "0";
    document.body.dataset.role = compte ? compte.role : "";
    if (!compte) {
      const lien = document.createElement("a");
      lien.href = "/auth/login-page";
      lien.textContent = tr("Connexion");
      zone.append(lien);
    } else if (compte.must_change_password && window.location.pathname !== "/auth/mot-de-passe") {
      window.location.assign("/auth/mot-de-passe?next=" + encodeURIComponent(window.location.pathname + window.location.search));
      return;
    } else {
      const menuCompte = document.createElement("details");
      menuCompte.className = "menu-liste";
      const resumeCompte = document.createElement("summary");
      resumeCompte.textContent = compte.name;
      const panneauCompte = document.createElement("div");
      panneauCompte.className = "menu-panneau";
      if (!compte.must_change_password) {
        const espace = document.createElement("a");
        espace.href = workspaceUrl(compte.role);
        espace.textContent = tr("Mon espace");
        const motDePasse = document.createElement("a");
        motDePasse.href = "/auth/mot-de-passe";
        motDePasse.textContent = tr("Mot de passe");
        const parametres = document.createElement("a");
        parametres.href = "/auth/parametres";
        parametres.textContent = tr("Paramètres");
        panneauCompte.append(espace, parametres, motDePasse);
        const liens = [
          ["/communaute/messages", "Messages"],
          ["/communaute/signaler", "Signaler un compte ou une fiche"]
        ];
        if (["moderator", "admin", "owner"].includes(compte.role)) {
          liens.push(["/communaute/moderation", "Modération et messages"]);
        }
        if (compte.role === "owner") {
          liens.push(["/owner/configuration", "Configuration du site"], ["/owner/stockage", "Stockage"]);
        }
        for (const [adresse, texte] of liens) {
          const lien = document.createElement("a");
          lien.href = adresse;
          lien.textContent = tr(texte);
          panneauCompte.append(lien);
        }
        if (compte.role === "owner") {
          const signalements = document.createElement("a");
          signalements.href = "/contact/signalements";
          signalements.textContent = tr("Signalements");
          panneauCompte.append(signalements);
        }
      }
      const sortie = document.createElement("a");
      sortie.href = "/auth/logout-page";
      sortie.textContent = tr("Déconnexion");
      panneauCompte.append(sortie);
      menuCompte.append(resumeCompte, panneauCompte);
      zone.append(menuCompte);
      const salut = document.getElementById("salut");
      if (salut) salut.textContent = tr("Bonjour") + " " + compte.name + " " + compte.surname + ".";
    }
    document.dispatchEvent(new CustomEvent("compte-connu", { detail: compte }));
  });
}

function closeMenusOnAction() {
  document.addEventListener("click", function (event) {
    const choix = event.target.closest(".menu-panneau a, .menu-panneau button");
    if (!choix) return;
    const menu = choix.closest("details.menu-liste");
    if (menu) menu.open = false;
  });
}

function initializeCookieNotice() {
  const bandeau = document.getElementById("banniere-cookies");
  const bouton = document.getElementById("cookies-ok");
  if (!bandeau || !bouton) return;
  if (localStorage.getItem("fiches-cookies") === "compris") return;
  bandeau.hidden = false;
  bouton.addEventListener("click", function () {
    localStorage.setItem("fiches-cookies", "compris");
    bandeau.hidden = true;
  });
}

document.addEventListener("DOMContentLoaded", function () {
  renderNavigation();
  initializeCookieNotice();
  closeMenusOnAction();
  const flash = sessionStorage.getItem("flash");
  if (!flash) return;
  sessionStorage.removeItem("flash");
  showStatus("statut", flash, "ok");
});

document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll("form[data-api-form]").forEach(function (formulaire) {
    formulaire.addEventListener("submit", async function (event) {
      event.preventDefault();
      const boutons = formulaire.querySelectorAll('button[type="submit"]');
      const corps = new FormData(formulaire);
      if (event.submitter && event.submitter.name) {
        corps.set(event.submitter.name, event.submitter.value);
      }
      boutons.forEach(function (bouton) { bouton.disabled = true; });
      const destination = formulaire.getAttribute("action") || window.location.href;
      const reponse = await api(destination, { method: "POST", body: corps });
      boutons.forEach(function (bouton) { bouton.disabled = false; });
      if (reponse.ok && reponse.data.redirect) {
        window.location.assign(reponse.data.redirect);
        return;
      }
      if (reponse.ok) formulaire.reset();
      showInlineStatus(formulaire, reponse.data.message || reponse.data.error || tr("Action impossible."), reponse.ok ? "ok" : "erreur");
    });
  });
});
