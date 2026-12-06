/* Reset the cookie notice acknowledgement without clearing the session. */

document.addEventListener("DOMContentLoaded", function () {
  const bouton = document.getElementById("cookies-oublier");
  if (!bouton) return;
  bouton.addEventListener("click", function () {
    localStorage.removeItem("fiches-cookies");
    showStatus("statut", tr("Le bandeau réapparaîtra au prochain affichage."), "ok");
  });
});
