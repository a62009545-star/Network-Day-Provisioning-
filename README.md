# Network Upgrade – NI

An interactive process visualization for presenting live, in one file: `network-upgrade-ni.html`.

**To open it:** double-click the file and it opens in Chrome. It needs no internet, no install and no build step.

## Modes (press `E` to switch)
- **Present** is a clean view with no editing controls. You move through it by hand: `→` / `Space` / `PgDn` for next, `←` / `PgUp` for previous,
  `Home` / `End`, `O` for overview, `F` for fullscreen, `Esc` to close the detail panel, and `1`–`9` to pick a path at a branch.
  You can also click any block to jump to it.
- **Configure** is the editor: add, duplicate, delete and drag blocks (with snap and alignment guides), connect blocks, label arrows,
  build detail panels, set the presentation order, upload a logo, and change the global settings.

## Data
- Your work autosaves to this browser's localStorage.
- Use **Export JSON** to make a backup or to move the flow to another machine, and **Import JSON** to load it.
  Uploaded images, including the logo, are embedded in the export.
- **Reset to sample** brings back the 9-step placeholder flow.

## Deploying to Cloudflare Pages
The ready-to-serve site is in `site/`: `index.html`, a `flow.json` snapshot of the shared flow, `assets/` with its images, and `_headers` with the caching rules.

- **Upload directly:** in the Cloudflare dashboard, go to **Workers & Pages**, then **Create**, then the **Pages** tab, then **Upload assets**. Name the project, then drag in the `site` folder (or the zip of it).
- **Deploy from GitHub:** go to **Workers & Pages**, then **Create**, then **Pages**, then **Connect to Git**, and pick this repository. Leave the build command empty, set the build output directory to `site`, and pick the branch to deploy.
- **Deploy from the command line:**

```bash
npx wrangler pages deploy site --project-name network-upgrade-ni
```

On a static host, the page loads `flow.json`. Edits made there in Configure are saved only in that browser. A new deployment replaces those local edits.

To refresh the snapshot after editing on claude.ai, export the shared document and rebuild:

```bash
python3 scripts/build_site.py <shared-flow.json> <images-dir>
```
