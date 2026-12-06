/* Handle sheet edits for students, moderators, and administrators. */

document.addEventListener("DOMContentLoaded", function () {
  const metadata = readJson("fiche-data") || {};
  const formulaire = document.getElementById("form-modifier");
  const selecteur = mountCourseSelector(document.getElementById("selecteur"), {
    valeurs: {
      matiere: metadata.matiere,
      classe: metadata.classe,
      specialite: metadata.specialite
    }
  });
  selecteur.demarrer();

  formulaire.addEventListener("submit", function (event) {
    event.preventDefault();
    const choix = selecteur.lire();
    if (!choix) {
      showStatus("statut", tr("Choisis une matière, une classe et une spécialité."), "erreur");
      return;
    }
    const bouton = formulaire.querySelector("button[type=submit]");
    bouton.disabled = true;
    const data = new FormData(formulaire);
    data.set("matiere", choix.matiere);
    data.set("classe", choix.classe);
    data.set("specialite", choix.specialite);
    api(formulaire.dataset.saveUrl, { method: "POST", body: data }).then(function (reponse) {
      bouton.disabled = false;
      if (!reponse.ok) {
        showStatus("statut", reponse.data.error || tr("Enregistrement impossible"), "erreur");
        return;
      }
      window.location.assign(formulaire.dataset.retourUrl);
    });
  });
});
