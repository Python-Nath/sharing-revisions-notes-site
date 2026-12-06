/* Confirm logout before clearing the session cookies. */

document.addEventListener("DOMContentLoaded", function () {
  document.getElementById("form-sortie").addEventListener("submit", function (event) {
    event.preventDefault();
    api("/auth/logout", { method: "POST" }).then(function (reponse) {
      if (!reponse.ok) {
        showStatus("statut", reponse.data.error || tr("Déconnexion impossible"), "erreur");
        return;
      }
      window.location.assign("/accueil");
    });
  });
});
