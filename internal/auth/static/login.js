/* Submit credentials in a JSON body. */

document.addEventListener("DOMContentLoaded", function () {
  const config = readJson("login-config") || { next: "/accueil" };
  const formulaire = document.getElementById("form-login");

  function openWorkspace(compte, retour) {
    if (compte.must_change_password) {
      window.location.assign("/auth/mot-de-passe?next=" + encodeURIComponent(config.next));
    } else if (compte.initial_setup) {
      window.location.assign("/owner/configuration");
    } else if (compte.theme_a_choisir === true || compte.theme === null) {
      window.location.assign("/auth/parametres?next=" + encodeURIComponent(retour));
    } else {
      window.location.assign(retour);
    }
  }

  document.addEventListener("compte-connu", function (event) {
    if (!event.detail) return;
    openWorkspace(event.detail, safeDestination(event.detail.role, config.next));
  });

  formulaire.addEventListener("submit", function (event) {
    event.preventDefault();
    const bouton = formulaire.querySelector("button");
    bouton.disabled = true;
    api("/auth/login", {
      method: "POST",
      json: {
        username: formulaire.username.value.trim(),
        password: formulaire.password.value,
        next: config.next
      }
    }).then(function (reponse) {
      bouton.disabled = false;
      if (!reponse.ok) {
        showStatus("statut", reponse.data.error || tr("Connexion impossible"), "erreur");
        return;
      }
      openWorkspace(reponse.data, reponse.data.home || workspaceUrl(reponse.data.role));
    });
  });
});
