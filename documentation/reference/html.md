# HTML and Jinja

[base.html](../../templates/base.html) provides a skip link, shared navigation, `main#contenu`, locale and theme attributes, the footer and cookie notice. Pages supply their title, content and script blocks. A page may also set the main element’s attributes. Public and staff catalog pages use that block to share the wider desktop layout.

| Screen | Templates and client contract |
| --- | --- |
| Home and publishing | [index.html](../../templates/index.html) loads the course, search, result and publication interfaces. A complete course is required for publishing |
| Catalog controls | [filtres_fiches.html](../../templates/filtres_fiches.html) declares the search controls and the course selector mount. [resultats_fiches.html](../../templates/resultats_fiches.html) provides separate regions for default/course sheets and search results |
| Student dashboard | [user_dashboard.html](../../templates/user_dashboard.html) provides upload/download lists and an embedded JSON data block |
| Staff dashboard | [staff_dashboard.html](../../templates/staff_dashboard.html) shares catalog components and supplies a route prefix for authorized edits and removals |
| Account list and editor | [comptes.html](../../templates/comptes.html) supplies the search and account table, filled by JavaScript. [compte_formulaire.html](../../templates/compte_formulaire.html) adapts required fields for creation and editing |
| Sheet editor | [modifier.html](../../templates/modifier.html) declares title, description, optional replacement file and save/return URLs |
| Initial setup | [site_configuration.html](../../templates/site_configuration.html) groups appearance, disk thresholds and accounts. [setup_account.html](../../templates/setup_account.html) is both the first row and the reusable row template |
| Preferences | [parametres.html](../../templates/parametres.html) provides a language form and a separate theme preview and save form |
| Technical reports | [contact.html](../../templates/contact.html) submits title, description, priority and optional capture. [signalements.html](../../templates/signalements.html) renders the private report list |
| Community | [report_account.html](../../templates/report_account.html), [community_moderation.html](../../templates/community_moderation.html) and [notifications.html](../../templates/notifications.html) cover reports, staff actions and the inbox |
| Audit and disk usage | [audit.html](../../templates/audit.html), [audit_perso.html](../../templates/audit_perso.html) and [storage.html](../../templates/storage.html) expose regions for lists, charts, tabs, meters and tables |
| Account access | [Login](../../internal/auth/login/login.html), [password](../../internal/auth/mot-de-passe/mot-de-passe.html) and [logout](../../internal/auth/logout/logout.html) use dedicated controllers |
| Special and legal pages | [Error](../../templates/erreur.html), [suspension](../../templates/suspendu.html), and [legal templates](../../templates/legal) display short single-column content |

## Template and form conventions

- Use `tr(...)` for product copy and `tojson` for JSON data consumed by JavaScript. Translated labels and stored keys serve different purposes.
- `data-api-form` attaches the shared form handler. Account creation, reporting and site setup use it. Login, publication and sheet editing have dedicated handlers.
- Keep field names aligned with the route that reads them. Initial account rows repeat `username`, `password` and `role`. The server validates the lists together.
- Each control has a label. Instructions for a specific field use `aria-describedby`. Dynamic notifications use a status region. Keep real `select`, `button`, `a` and `details` elements for native semantics.
- Responsive tables wrap in an independently scrollable region. Messages use semantic `time`, and disk usage uses `meter` with its warning and critical thresholds.

The [template inventory](inventaire.md#html-and-jinja) lists Jinja blocks, fixed DOM IDs and script references by file.
