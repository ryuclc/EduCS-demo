# EduCS demo page

A lightweight project page for the EduCS Chinese–English educational speech dataset.

- **Dataset:** <https://modelscope.cn/datasets/ryuclc/EduCS>
- **Page source:** <https://github.com/ryuclc/EduCS-demo>

## Preview locally

Open `index.html` directly in a browser. The page is static and does not require a build, JavaScript, package installation, or external font services.

Alternatively, run this command from the repository root:

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Then open <http://127.0.0.1:8000> on the same machine. If running on a remote server, forward port 8000 through your SSH client before opening the local URL.

## Files

```text
EduCS-demo/
├── index.html          # Content, dataset links, and demo section
├── assets/
│   ├── styles.css      # Responsive desktop / mobile layout
│   └── favicon.svg
└── README.md
```

## Current content

- Dataset links to `ryuclc/EduCS` on ModelScope.
- Batch 1 statistics: 306,055 segments, 1,456.6505 hours, 21 speaker labels, and 169 Parquet shards.
- One real transcript excerpt, preserved verbatim; language colors are presentation only.
- An explicitly marked placeholder for future audio demonstrations; no playable audio or model results are included yet.
- Dataset licensing and third-party copyright notice. Dataset access and availability are governed by the ModelScope repository; the page does not imply that all files are already available.

Edit `index.html` to add paper information, authors, citation details, and audio samples when ready. Do not treat the dataset license as a license for this website's source code.

## Optional GitHub Pages deployment

After reviewing and pushing the files, configure the repository's **Settings → Pages** to deploy from the `main` branch, `/ (root)` folder. All assets use relative paths so the page can also be served under a repository subpath.

This local setup does not automatically enable GitHub Pages, push commits, or publish the website.
