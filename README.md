# EduCS demo page

A lightweight project page for the EduCS Chinese–English educational speech dataset.

- **Dataset:** <https://modelscope.cn/datasets/ryuclc/EduCS>
- **Page source:** <https://github.com/ryuclc/EduCS-demo>

## Preview locally

Open `index.html` directly in a browser. Audio files and transcripts are bundled with the page; no ModelScope login, API, build, package installation, or external font service is needed. Native audio controls and complete transcripts also work with JavaScript disabled. The small optional script adds playback-speed selection and pauses other recordings when one starts playing.

Alternatively, run this command from the repository root:

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Then open <http://127.0.0.1:8000> on the same machine. If running on a remote server, forward port 8000 through your SSH client before opening the local URL.

## Files

```text
EduCS-demo/
├── index.html          # Corpus recordings and synthesis comparisons
├── assets/
│   ├── styles.css      # Responsive desktop / mobile layout
│   ├── demo.js         # Player coordination and corpus playback speed
│   ├── synthesis.js    # Evaluation set and example controls
│   ├── synthesis.css
│   ├── favicon.svg
│   ├── audio/corpus/   # 11 unchanged source WAV segments
│   ├── audio/synthesis/ # 267 model outputs and 39 reference WAVs
│   └── data/corpus_samples.json  # Provenance, metadata, transcripts, SHA-256
├── scripts/
│   ├── build_corpus_demos.py
│   ├── build_synthesis_demos.py
│   └── check_corpus_demos.py
└── README.md
```

## Current content

- Dataset links to `ryuclc/EduCS` on ModelScope.
- Batch 1 statistics: 306,055 segments, 1,456.6505 hours, 21 speaker labels, and 169 Parquet shards.
- **11 real corpus recordings from 11 distinct speaker labels**, with the paper's 26.83-second example first.
- Every full transcript is copied from `gemini_checked_text`, including original capitalization, punctuation, spacing, and IPA; colored spans are presentation only.
- English words and letters, IPA, and punctuation are visually distinguished. The natural code-switching example has no IPA, illustrating the difference between ordinary words and isolated sound demonstrations.
- The synthesis section compares all available model outputs for each of the 39 selected evaluation texts. Each example includes the conditioning recording and its transcript.
- Dataset licensing and third-party copyright notice. Dataset access and availability are governed by the ModelScope repository; the page does not imply that all files are already available.

## Synthesis comparisons

| Evaluation set | Selected texts | Model outputs per text |
| --- | ---: | ---: |
| EduCS-eval | 14 | 8 |
| EduCS-eval-IPA | 15 | 5 |
| SeedTTS-zh | 5 | 8 |
| SeedTTS-en | 5 | 8 |

The displayed synthesis and reference texts come from the four-column evaluation manifests. Reference WAVs come from the corresponding Seed-TTS `prompt-wavs` path. Players use the original WAV files. With JavaScript disabled, each example still provides its transcripts and direct WAV links.

To rebuild this section from the selected filenames and the original audio, run

```bash
python3 scripts/build_synthesis_demos.py \
  --compare-pack /path/to/_compare_pack \
  --educs-eval /path/to/EduCS-eval \
  --seed-eval /path/to/seed-tts-eval
```

## Selected corpus recordings

| Source segment | Speaker label | Duration (s) | What to listen for |
| --- | --- | ---: | --- |
| `Ct696ri5-01-008` | `educs_005` | 26.830 | Fig. 2b. The teacher spells U R E, says sure, demonstrates /ʊə/ and /ʃ/, and models both the question and its answer. |
| `Il32ry82-01-000` | `educs_007` | 16.155 | W versus /w/, O R, /ɜː/, D, /d/, word |
| `5QQSV4jE-00-014` | `educs_009` | 11.725 | Natural Chinese–English switching without IPA |
| `1M9JPv0u-01-017` | `educs_002` | 16.900 | B E A R D, beard/bread spelling contrast, /ɪə/ |
| `zZ9KV9TZ-02-004` | `educs_012` | 14.185 | English sentences, O O R and A, /ɔː/ |
| `g8ta3yOo-03-003` | `educs_006` | 16.020 | The teacher asks about the sound of Z and demonstrates /z/. |
| `8ZiIZdFa-00-004` | `educs_019` | 17.910 | Written letters versus initial sounds in the a/an explanation |
| `tBhZSvI3-00-014` | `educs_021` | 16.525 | /bæ/ + /g/, bag, letter C, quoted pronunciation corrections |
| `64RvewuQ-03-006` | `educs_008` | 25.255 | C H, /k/ versus /tʃ/, Chinese explanation, quoted English sentence |
| `uw8o7BcP-00-006` | `educs_004` | 17.670 | about/family, letter references, /ə/ versus /æ/ and /ɪ/ |
| `PgyQfgb6-02-015` | `educs_011` | 15.735 | Linking /r/ and /ɪ/ across “there is” in a full sentence |

These are complete **existing source WAV segments** from the prepared dataset, not full original online videos. They are copied byte-for-byte: 24 kHz mono PCM16, with no further trimming, concatenation, gain normalization, resampling, or lossy encoding. The downloadable Parquet release separately uses 48 kHz Opus. Displayed durations are rounded; `corpus_samples.json` records exact frame-based durations.

The first sample is the 26.83-second paper example. The rest broaden feature and speaker coverage, rather than claiming to be a random evaluation set. Selection is based on source annotations; byte integrity and text equality checks do not replace a human listening review. Speaker codes come from the existing EduCS speaker map and do not imply anonymous or speaker-disjoint evaluation data.

## Rebuild the real-corpus section

With access to the original source directory and speaker map, run:

```bash
python3 scripts/build_corpus_demos.py \
  --source-root /path/to/educs/batch1/data \
  --speaker-map /path/to/educs_speaker_map.json
```

This standard-library-only script reads the selected records from the original per-part JSONL files, validates speaker labels and WAV format, copies their WAV bytes, generates the public metadata manifest, and replaces only the HTML between the `CORPUS_DEMOS` markers. Edit the selection and listening notes in the script, not the generated transcript markup. The source dataset is never modified. Public provenance uses paths relative to the dataset root, not machine-specific absolute paths.

Check the bundled WAVs, SHA-256 values, exact transcripts, links, and speaker count with `python3 scripts/check_corpus_demos.py`. Add `--source-root /path/to/educs/batch1/data` to additionally compare the copied audio and transcripts directly against the source dataset.

Edit the remaining parts of `index.html` to add paper information, authors, and citation details when ready. The dataset license is not a license for this website's source code. Publication of source recordings requires appropriate permission; file copying and automated checks do not establish redistribution rights. Verify the selected samples' release permissions before publishing.

## Optional GitHub Pages deployment

After reviewing and pushing the files, configure the repository's **Settings → Pages** to deploy from the `main` branch, `/ (root)` folder. All assets use relative paths so the page can also be served under a repository subpath.

This local setup does not automatically enable GitHub Pages, push commits, or publish the website.
