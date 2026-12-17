# Frontend

Static web client. No build step — serve this directory as the web root.

| Path | Contents |
|---|---|
| `index.html` | Application shell: the customer screen and the support dashboard with the Human Review queue |
| `app.js` | Ticket submission, classification results, dashboard and review behaviour |
| `styles.css` | Shared layout and styling |
| `runtime-config.js` | API locations |
| `customer-chat/` | Customer conversation page: `index.html`, `chat.js`, `chat.css` and its assets, embedded in the shell as an iframe |
| `settings/` | `model-settings.js` — provider and local-model selectors |
| `assets/providers/` | Provider and model icons, see the notice in that folder |

Script and asset URLs are resolved relative to the containing HTML page.
