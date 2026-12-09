# Website V3 — CMS foundation

This is a source package, not a live deployment. Keep a backup of the current main branch. Use a staging branch for review first. Do not delete existing files. Upload all source files including hidden `.github` (Git command line or GitHub Desktop recommended). Do not upload `dist` as source. The source repository is `rashedulislam-env/rashedulislam-env.github.io`.

## Activate GitHub Pages build
1. In repository Settings > Pages, change Source to GitHub Actions. Commit the source package to main only after review. The included workflow builds `dist` and deploys that directory. Run the workflow manually if necessary. Keep the custom domain and existing DNS settings. Check the Actions log and public website. If deployment fails, revert the commit and restore the previous Pages source.
2. The CMS stores content in `cms/content`; templates are in `cms/templates`; design remains in `styles.css`. Do not edit generated HTML to make content changes. The source includes original V2 HTML as a fallback and reference.

## Activate secure login
1. In GitHub Settings > Developer settings > OAuth Apps, register a new OAuth app. Homepage URL: https://mdrashedulislam.com. Authorization callback URL: https://auth.mdrashedulislam.com/callback.
2. In Cloudflare Workers & Pages create a Worker using `auth/worker.js` (module syntax). Add secret bindings `GITHUB_CLIENT_ID` and `GITHUB_CLIENT_SECRET` using the OAuth app credentials. Never commit these credentials or share them in chat.
3. Add custom domain `auth.mdrashedulislam.com` to that Worker. The worker restricts sign-in to GitHub login `rashedulislam-env` and token delivery to the exact public site origin. OAuth requests public_repo scope; this assumes a public source repository. GitHub may grant access to other public repositories of that account, so review consent carefully. No password is stored on the site.
4. Visit https://mdrashedulislam.com/admin/ and sign in. Test on a noncritical draft. Editorial workflow saves drafts in GitHub branches; publish merges content and triggers the Pages build. Check deployment before relying on the update. The admin shell is public, but writes require GitHub authorization. Draft branches in a public repo are not confidential.

## Routine editing
Blogs and projects have separate records. Use the Markdown editor for body content, upload a cover image, enter actual publication date (date label) and historical topic context separately. Existing URL slugs are preserved; do not rename files. Profile & résumé has image and PDF upload fields. Professional pages have advanced HTML content editors; do not alter markup unless comfortable with HTML. Delete is disabled for blogs/projects to protect URLs. Design changes are still developer-only, not a dashboard control. Media uploaded to a public repository is public; never upload private student IDs or credentials.

## Known limitations
The OAuth handshake and GitHub Actions deployment require live setup and testing. The five digital project descriptions are imported from the public portfolio data.js, not full code or validated results. Seven academic project bodies remain V2 summaries; original available figures are shown on detail pages. Repeated blog photos have been removed rather than replaced with unlicensed or irrelevant photos; upload individual covers in CMS. Existing blog text and historical date labels remain; the 15 editorial drafts still need review. Professional page content is editable as HTML, not yet structured field-by-field. No live site changes were made. Keep V2 backup.
