/* Render metrics scoped to the signed-in student. */

document.addEventListener("DOMContentLoaded", function () {
  let audit = readJson("audit-data");

  function formatNumber(valeur) {
    return Number(valeur || 0).toLocaleString(document.documentElement.lang);
  }

  function formatBytes(valeur) {
    const n = Number(valeur || 0);
    const unites = [tr("o"), tr("Ko"), tr("Mo"), tr("Go")];
    let reste = n;
    let index = 0;
    while (reste >= 1024 && index < unites.length - 1) {
      reste /= 1024;
      index += 1;
    }
    const texte = index === 0
      ? String(Math.round(reste))
      : reste.toLocaleString(document.documentElement.lang, { maximumFractionDigits: 1 });
    return texte + " " + unites[index];
  }

  function formatShortDate(iso) {
    if (!iso) return "—";
    const date = new Date(iso);
    if (Number.isNaN(date.getTime())) return iso;
    return date.toLocaleString(document.documentElement.lang);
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
    const entete = document.createElement("tr");
    colonnes.forEach(function (colonne) {
      const th = document.createElement("th");
      th.textContent = colonne;
      entete.append(th);
    });
    const thead = document.createElement("thead");
    thead.append(entete);
    const corps = document.createElement("tbody");
    lignes.forEach(function (cellules) {
      const tr = document.createElement("tr");
      cellules.forEach(function (cellule) {
        const td = document.createElement("td");
        td.textContent = cellule == null ? "" : String(cellule);
        tr.append(td);
      });
      corps.append(tr);
    });
    table.append(thead, corps);
    enveloppe.append(table);
    return enveloppe;
  }

  function formatCourse(fiche) {
    return [fiche.matiere, fiche.classe, fiche.specialite].filter(Boolean).map(tr).join(" · ");
  }

  function audience(valeur) {
    if (valeur === "auteur") return tr("Tous les utilisateurs");
    if (valeur === "equipe") return tr("Équipe");
    if (valeur === "les_deux") return tr("Utilisateurs et équipe");
    return valeur || "";
  }

  function auditStatus(valeur, responsable) {
    if (valeur === "valide") return tr("Validé") + (responsable ? (" " + tr("par") + " ") + responsable : "");
    if (valeur === "pris") return tr("Pris en charge") + (responsable ? (" " + tr("par") + " ") + responsable : "");
    return tr("En attente");
  }

  function renderSearchResults() {
    if (!audit) return;
    const resume = audit.resume || {};
    const commentaires = resume.commentaires || {};
    const zone = clearOptions("zone-resume");
    zone.append(
      buildMetricCard(tr("Fiches"), formatNumber(resume.fiches)),
      buildMetricCard(tr("Volume"), formatBytes(resume.octets)),
      buildMetricCard(tr("Étoiles reçues"), formatNumber(resume.etoiles)),
      buildMetricCard(tr("Téléchargements"), formatNumber(resume.telechargements), tr("de tes fiches")),
      buildMetricCard(tr("Commentaires ouverts"), formatNumber(commentaires.ouverts)),
      buildMetricCard(tr("Pris en charge"), formatNumber(commentaires.pris)),
      buildMetricCard(tr("Validés"), formatNumber(commentaires.valides))
    );
    const graphique = document.getElementById("graphique-perso");
    if (graphique && typeof barreAnimee === "function") {
      graphique.replaceChildren();
      const maxEtoiles = (audit.liste || []).reduce(function (max, fiche) {
        return Math.max(max, fiche.etoiles || 0);
      }, 0);
      (audit.liste || []).slice(0, 8).forEach(function (fiche) {
        graphique.append(renderBarChart(
          fiche.titre,
          fiche.etoiles || 0,
          maxEtoiles || 1,
          formatNumber(fiche.etoiles) + (" " + tr("étoiles"))
        ));
      });
      if (!(audit.liste || []).length) {
        const vide = document.createElement("p");
        vide.className = "vide";
        vide.textContent = tr("Aucune fiche à dessiner.");
        graphique.append(vide);
      }
    }
    const plus = document.getElementById("zone-plus");
    plus.textContent = audit.plus_etoilee
      ? (tr("Ta fiche la plus étoilée :") + " ") + audit.plus_etoilee.titre
        + " (" + formatNumber(audit.plus_etoilee.etoiles) + ")."
      : tr("Aucune de tes fiches n'a encore d'étoile.");

    clearOptions("zone-fiches").append(renderTable(
      [tr("Titre"), tr("Cours"), tr("Étoiles"), tr("Commentaires"), tr("Taille")],
      (audit.liste || []).map(function (fiche) {
        const suivi = fiche.commentaires || {};
        const detail = formatNumber(suivi.ouverts) + " " + tr("ouverts,") + " "
          + formatNumber(suivi.pris) + " " + tr("pris,") + " "
          + formatNumber(suivi.valides) + (" " + tr("validés"));
        return [fiche.titre, formatCourse(fiche), formatNumber(fiche.etoiles), detail, formatBytes(fiche.octets)];
      }),
      tr("Tu n'as pas encore publié de fiche.")
    ));

    clearOptions("zone-commentaires").append(renderTable(
      [tr("Fiche"), tr("Commentaire"), tr("Visible par"), tr("État"), tr("Quand")],
      (audit.commentaires_recents || []).map(function (ligne) {
        return [
          ligne.fiche + (ligne.matiere ? " · " + tr(ligne.matiere) : ""),
          ligne.texte,
          audience(ligne.audience),
          auditStatus(ligne.statut, ligne.responsable),
          formatShortDate(ligne.le)
        ];
      }),
      tr("Aucun commentaire à lire.")
    ));
  }

  document.getElementById("bouton-actualiser").addEventListener("click", function () {
    api("/users/audit.json").then(function (reponse) {
      if (reponse.status === 401) {
        window.location.assign("/auth/login-page?next=/users/audit");
        return;
      }
      if (!reponse.ok) {
        showStatus("statut", reponse.data.error || tr("Relevé indisponible"), "erreur");
        return;
      }
      audit = reponse.data;
      renderSearchResults();
      showStatus("statut", tr("Relevé actualisé."), "ok");
    });
  });

  renderSearchResults();
});
