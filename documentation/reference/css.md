# CSS system

[static/style.css](../../static/style.css) is the style sheet for the application. The documentation viewer has its own layout.

## Theme tokens

The base palette is Paper. Azur and Night override the same tokens on `data-theme`. Night also uses the dark native color scheme. Small theme previews scope their palette to the preview.

| Token family | Purpose |
| --- | --- |
| `--papier`, `--carte`, `--surface` | Page, panel and field surfaces |
| `--encre`, `--encre-douce` | Main text and secondary information |
| `--ligne`, `--trait`, `--ombre` | Borders, contrasts and elevation |
| `--foret`, `--foret-fonce`, `--sur-accent`, `--accent-doux` | Primary actions, links and selection |
| `--focus`, `--danger`, `--danger-doux` | Focus outlines, destructive actions and error surfaces |
| `--table-entete`, `--table-alterne`, `--role-*` | Table and badge colors |
| `--duree`, `--courbe` | Shared transition duration and easing |

## Components and states

- `intro-catalogue` groups the page title and contextual actions. `panneau-formulaire` controls padding on shorter forms and error pages.
- `champ` groups controls with labels. Shared rules handle the control border, disabled state, invalid state and visible keyboard focus.
- Simple `select` controls use the themed picker when the browser supports `base-select` and `::picker(select)`. The picker retains the platform control’s keyboard behavior. The chevron flips when opened, a check marks the selection and the focus outline follows the theme. Other browsers use the native menu.
- `bouton`, `bouton-secondaire` and `bouton-danger` indicate primary, secondary and destructive actions.
- `table-scroll` keeps table overflow local and shows focus. `comptes` is the table surface and separator system. `table-gestion` sets the wider minimum and action column only for account management.
- `flux-messages` bounds reading width. `meta-message`, `etat-vide` and pagination maintain consistent states across reports and the inbox.

## Width and layout

- The account form switches to two columns at 40 rem. Long fields and instructions can span the full form.
- At 46 rem and wider, the home and staff catalog retain filters at the side. The wider catalog wrapper can reach 104 rem. The results list places one sheet per row. Each row has a themed course label, grouped metadata and visible actions. The content and action columns wrap independently when space is limited. The filters remain reachable above the results on narrow screens.
- At 64 rem of width and 48 rem of height, the sidebar can stick while scrolling. The responsive header and panels adapt at narrower widths.
- Menus, buttons and tabs wrap. Large tables scroll independently. The cookie notice leaves room at the bottom of narrow pages. Motion-aware users get reduced transitions.

Verify the default, focused, error and selected states in Paper, Azur and Night. Check the catalog at narrow and wide sizes, and test that account actions remain reachable while the table scrolls. See the [complete token inventory](inventaire.md#css-variables).
