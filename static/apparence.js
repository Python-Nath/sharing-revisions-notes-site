document.addEventListener("DOMContentLoaded", function () {
  const formulaire = document.getElementById("form-apparence");
  const bouton = formulaire.querySelector('button[type="submit"]');
  formulaire.addEventListener("change", function (event) {
    if (event.target.name === "theme") {
      document.documentElement.dataset.theme = event.target.value;
      afficherStatut("statut-apparence", "", "");
    }
  });
  formulaire.addEventListener("submit", async function (event) {
    event.preventDefault();
    bouton.disabled = true;
    const reponse = await api(formulaire.action, { method: "POST", body: new FormData(formulaire) });
    bouton.disabled = false;
    if (reponse.ok && reponse.data.redirect) {
      window.location.assign(reponse.data.redirect);
      return;
    }
    afficherStatut("statut-apparence", reponse.data.message || reponse.data.error || tr("Enregistrement impossible."), reponse.ok ? "ok" : "erreur");
  });
});
