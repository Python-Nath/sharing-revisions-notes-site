/* Render role-dependent actions and rely on the server to enforce permissions. */

document.addEventListener("DOMContentLoaded", function () {
  const config = document.getElementById("comptes-config");
  const prefixe = config.dataset.prefix;
  const peutRoles = config.dataset.roles === "1";
  const proprietaire = config.dataset.owner === "1";
  const moi = config.dataset.moi;
  const comptes = readJson("comptes-data") || [];
  const corps = document.getElementById("corps-comptes");

  function render(liste) {
    corps.replaceChildren();
    liste.forEach(addRow);
  }

  function buildTableCell(texte) {
    const td = document.createElement("td");
    td.textContent = texte;
    return td;
  }

  function buildBadge(texte, classe) {
    const td = document.createElement("td");
    const contenu = document.createElement("span");
    contenu.className = "compte-etiquette " + classe;
    contenu.textContent = texte;
    td.append(contenu);
    return td;
  }

  function addRow(compte) {
    const ligne = document.createElement("tr");
    ligne.append(
      buildTableCell((compte.name || "") + " " + (compte.surname || "")),
      buildTableCell(compte.username || ""),
      buildBadge(roleLabel(compte.role), "compte-role-" + compte.role),
      buildBadge(compte.is_ban ? tr("Suspendu") : tr("Actif"), compte.is_ban ? "compte-suspendu" : "compte-actif")
    );
    const actions = document.createElement("td");

    if (compte.id === moi) {
      actions.textContent = tr("C'est toi");
    } else if (compte.role === "owner") {
      actions.textContent = tr("Propriétaire");
    } else if ((peutRoles && (proprietaire || compte.role !== "admin")) || compte.role === "user") {
      const commandes = document.createElement("div");
      commandes.className = "actions-compte";
      actions.append(commandes);
      if (peutRoles) {
        const modifier = document.createElement("a");
        modifier.href = prefixe + "/comptes/" + encodeURIComponent(compte.id) + "/modifier";
        modifier.className = "bouton bouton-secondaire";
        modifier.textContent = tr("Modifier");
        modifier.setAttribute("aria-label", "Modifier le compte " + compte.username);
        commandes.append(modifier);
        const select = document.createElement("select");
        [
          ["user", tr("Élève")],
          ["moderator", tr("Modérateur")],
          ["admin", tr("Administrateur")]
        ].filter(function (paire) {
          return proprietaire || paire[0] !== "admin";
        }).forEach(function (paire) {
          const option = document.createElement("option");
          option.value = paire[0];
          option.textContent = paire[1];
          if (paire[0] === compte.role) option.selected = true;
          select.append(option);
        });
        select.setAttribute("aria-label", (tr("Nouveau rôle de") + " ") + compte.username);
        const enregistrer = document.createElement("button");
        enregistrer.type = "button";
        enregistrer.className = "bouton bouton-secondaire";
        enregistrer.textContent = tr("Enregistrer");
        enregistrer.addEventListener("click", function () {
          enregistrer.disabled = true;
          api(prefixe + "/dashboard/role/" + encodeURIComponent(compte.id), {
            method: "POST",
            json: { role: select.value }
          }).then(function (reponse) {
            enregistrer.disabled = false;
            if (!reponse.ok) {
              showStatus("statut", reponse.data.error || tr("Changement impossible"), "erreur");
              return;
            }
            window.location.reload();
          });
        });
        const choix = document.createElement("details");
        choix.className = "menu-liste";
        choix.name = "edition-role";
        const resume = document.createElement("summary");
        resume.textContent = tr("Changer le rôle");
        const barre = document.createElement("div");
        barre.className = "menu-panneau";
        const formulaireRole = document.createElement("div");
        formulaireRole.className = "form-role-compte";
        formulaireRole.append(select, enregistrer);
        barre.append(formulaireRole);
        choix.append(resume, barre);
        commandes.append(choix);
      }
      if (peutRoles || compte.role === "user") {
        const suspendre = document.createElement("button");
        suspendre.type = "button";
        suspendre.className = "bouton bouton-danger";
        suspendre.textContent = compte.is_ban ? tr("Réactiver") : tr("Suspendre");
        suspendre.addEventListener("click", function () {
          const action = compte.is_ban ? "unban" : "ban";
          const question = compte.is_ban
            ? tr("Réactiver ce compte ?")
            : tr("Suspendre ce compte ? Il ne pourra plus se connecter.");
          if (!window.confirm(question)) return;
          api(prefixe + "/dashboard/" + action + "/" + encodeURIComponent(compte.id), {
            method: "POST"
          }).then(function (reponse) {
            if (!reponse.ok) {
              showStatus("statut", reponse.data.error || tr("Action impossible"), "erreur");
              return;
            }
            window.location.reload();
          });
        });
        commandes.append(suspendre);
      }
    } else {
      actions.textContent = tr("Aucune action");
    }

    ligne.append(actions);
    corps.append(ligne);
  }

  const formulaire = document.getElementById("form-recherche");
  let delai = 0;
  let serie = 0;

  function searchCriteria() {
    const params = new URLSearchParams();
    if (!formulaire) return params;
    new FormData(formulaire).forEach(function (valeur, cle) {
      const texte = String(valeur || "").trim();
      if (texte) params.set(cle, texte);
    });
    return params;
  }

  function runSearch() {
    const params = searchCriteria();
    const ticket = ++serie;
    if (!params.toString()) {
      render(comptes);
      showStatus("statut", "", "");
      return;
    }
    api(prefixe + "/comptes/recherche?" + params.toString()).then(function (reponse) {
      if (ticket !== serie) return;
      if (reponse.status === 401) {
        window.location.assign("/auth/login-page?next=" + encodeURIComponent(window.location.pathname));
        return;
      }
      if (!reponse.ok) {
        showStatus("statut", reponse.data.error || tr("Recherche impossible"), "erreur");
        return;
      }
      render(reponse.data.comptes || []);
      showStatus(
        "statut",
        reponse.data.tronque ? tr("Liste limitée aux 100 premiers comptes.") : "",
        reponse.data.tronque ? "ok" : ""
      );
    });
  }

  function scheduleSearch() {
    window.clearTimeout(delai);
    delai = window.setTimeout(runSearch, 250);
  }

  if (formulaire) {
    formulaire.addEventListener("submit", function (event) {
      event.preventDefault();
      window.clearTimeout(delai);
      runSearch();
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

  const tout = document.getElementById("bouton-tous");
  if (tout) {
    tout.addEventListener("click", function () {
      if (formulaire) formulaire.reset();
      render(comptes);
      showStatus("statut", "", "");
    });
  }

  render(comptes);
});
