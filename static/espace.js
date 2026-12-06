/* Render the student dashboard from data already embedded in the page. */

document.addEventListener("DOMContentLoaded", function () {
  const data = readJson("fiches-data") || { envoyes: [], telecharges: [] };

  function fillOptions(zone, fiches, avecActions) {
    zone.replaceChildren();
    if (!fiches.length) {
      const vide = document.createElement("p");
      vide.className = "vide";
      vide.textContent = tr("Rien ici pour le moment.");
      zone.append(vide);
      return;
    }
    fiches.forEach(function (fiche) {
      const actions = avecActions ? [
        {
          libelle: tr("Modifier"),
          href: "/users/dashboard/modify/" + encodeURIComponent(fiche.id)
        },
        {
          libelle: tr("Supprimer"),
          classe: "bouton-danger",
          onClick: function () {
            deleteSheet("/users/dashboard/delete/" + encodeURIComponent(fiche.id));
          }
        }
      ] : [];
      zone.append(buildSheetCard(fiche, actions));
    });
  }

  fillOptions(document.getElementById("envoyes"), data.envoyes || [], true);
  fillOptions(document.getElementById("telecharges"), data.telecharges || [], false);
});
