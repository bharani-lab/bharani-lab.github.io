# Bharani Lab website

A free Quarto website for GitHub Pages. The publication list updates itself from PubMed on the 1st of every month.

## Put it online (about 20 minutes, all in the browser)

1. Sign in to GitHub as **bharani-lab** and create a new **public** repository named exactly `bharani-lab.github.io`. Leave "Add a README" unticked.
2. On the empty repository page, click **uploading an existing file**. Drag in everything from this folder, including the `.github` folder, then click **Commit changes**.
3. Go to **Settings → Pages** and set **Source** to **GitHub Actions**.
4. Open the **Actions** tab. The run "Update publications and publish site" starts by itself; if it doesn't, click it and press **Run workflow**. When it shows a green tick, the site is live at https://bharani-lab.github.io.
5. Once the new site looks right, you can delete the Wix site. Its banner, logo, word cloud, your photo, Aslam's photo, the eight gallery photos, the team bios and the publication list are all copied here.

## Change something

Open any `.qmd` file on GitHub, click the pencil icon, edit the text, and click **Commit changes**. The site rebuilds in about two minutes.

| To change | Edit |
| --- | --- |
| Home page text, profile links, ORCID | `index.qmd` |
| Research themes | `research.qmd` |
| Lab members | `people.qmd` (confirm the roles marked "confirm role") |
| Gallery photos and captions | `gallery.qmd`, photos in `images/gallery/` |
| Open positions | `join.qmd` |
| Talks, awards, news | `news.qmd` |
| Code and tools | `tools.qmd` |
| Menu, footer, site title | `_quarto.yml` |

## Publications

- `scripts/update_publications.py` searches PubMed with the query in `data/pubmed_query.txt` and writes `_publications.md` and `_latest.md`. Don't edit those two files by hand; they are overwritten.
- A paper that isn't yours: add its PubMed ID to `data/exclude_pmids.txt`.
- A paper PubMed misses: add a line to `data/extra_publications.md`.
- To update now instead of waiting for the 1st: Actions tab → the workflow → **Run workflow**.

## Your own domain (optional, later)

Buy a domain, then in **Settings → Pages → Custom domain** enter it and follow GitHub's DNS steps. Change `site-url` in `_quarto.yml` to match.

## Photos

The pictures in `images/` were copied from the Wix pages at the size Wix showed them, so your photo (175 × 236 pixels) and Aslam's are small. Replace `images/bharani.jpg` with a larger photo when you can, keeping the same file name. Swathi, Shreya and Praveenkumar had placeholder pictures on Wix; add their photos (with their consent) as `images/swathi.jpg`, `images/shreya.jpg` and `images/praveenkumar.jpg` and add an image line in `people.qmd` like the one for Aslam.
