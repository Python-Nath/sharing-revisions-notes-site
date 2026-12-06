/* Home shows the top sheets until a course or search is selected. */

document.addEventListener("DOMContentLoaded", function () {
  const fichiers = document.getElementById("fichiers");
  const heading = document.getElementById("titre-resultats");
  const searchResults = document.getElementById("resultats");
  const formulaire = document.getElementById("form-envoi");
  const invite = document.getElementById("invite-connexion");
  const publication = document.getElementById("publication");
  const raccourci = document.getElementById("raccourci-publication");
  let choix = null;
  let chargement = 0;
  let connecte = false;

  function updatePublicationVisibility() {
    const pret = Boolean(choix);
    publication.hidden = !pret;
    raccourci.hidden = !(pret && connecte);
    formulaire.hidden = !(pret && connecte);
    invite.hidden = !(pret && !connecte);
  }

  document.addEventListener("compte-connu", function (event) {
    connecte = Boolean(event.detail);
    updatePublicationVisibility();
  });

  function courseSheetsUrl() {
    return "/info/files/"
      + encodeURIComponent(choix.matiere) + "/"
      + encodeURIComponent(choix.classe) + "/"
      + encodeURIComponent(choix.specialite);
  }

  function loadSheets() {
    const ticket = ++chargement;
    const courseSelected = Boolean(choix);
    const title = courseSelected ? tr("Fiches disponibles") : tr("Fiches les plus étoilées");
    fichiers.dataset.defaultTitle = title;
    if (searchResults.hidden) heading.textContent = title;
    fichiers.replaceChildren();
    const attente = document.createElement("p");
    attente.className = "vide";
    attente.textContent = tr("Chargement des fiches…");
    fichiers.append(attente);
    api(courseSelected ? courseSheetsUrl() : "/info/top-sheets").then(function (reponse) {
      if (ticket !== chargement) return;
      fichiers.replaceChildren();
      if (!reponse.ok) {
        showStatus("statut", reponse.data.error || tr("Fiches indisponibles"), "erreur");
        return;
      }
      const liste = reponse.data.metadata || [];
      if (!liste.length) {
        const vide = document.createElement("p");
        vide.className = "vide";
        vide.textContent = tr(courseSelected ? "Aucune fiche pour ce cours." : "Aucune fiche.");
        fichiers.append(vide);
        return;
      }
      liste.forEach(function (fiche) {
        if (!fiche || !fiche.id) return;
        fichiers.append(buildSheetCard(fiche, []));
      });
    });
  }

  mountSheetSearch(document.getElementById("form-recherche"), document.getElementById("resultats"));

  const selecteur = mountCourseSelector(document.getElementById("selecteur"), {
    onChange: function (nouveau) {
      choix = nouveau;
      updatePublicationVisibility();
      loadSheets();
    }
  });
  loadSheets();
  selecteur.demarrer();

  formulaire.addEventListener("submit", function (event) {
    event.preventDefault();
    if (!choix) return;
    const bouton = formulaire.querySelector("button");
    bouton.disabled = true;
    const url = "/upload/"
      + encodeURIComponent(choix.matiere) + "/"
      + encodeURIComponent(choix.classe) + "/"
      + encodeURIComponent(choix.specialite);
    api(url, { method: "POST", body: new FormData(formulaire) }).then(function (reponse) {
      bouton.disabled = false;
      if (reponse.status === 401) {
        window.location.assign("/auth/login-page?next=/accueil");
        return;
      }
      if (!reponse.ok) {
        showStatus("statut", reponse.data.error || tr("Envoi impossible"), "erreur");
        return;
      }
      formulaire.reset();
      showStatus("statut", tr("Fiche publiée."), "ok");
      loadSheets();
    });
  });
});
