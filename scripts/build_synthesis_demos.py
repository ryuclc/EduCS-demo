#!/usr/bin/env python3
"""Bundle the selected comparison WAVs and render the synthesis section of index.html."""
import argparse
from html import escape
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
START = '<!-- SYNTHESIS:START -->'
END = '<!-- SYNTHESIS:END -->'
# Preserve the listening shortlist order within each evaluation set.
SETS = [
    ('educs-eval', 'EduCS-eval', 'educs.lst', 'zh', [
        '00004511-educs-00000608', '00004540-educs-00001391', '00004851-educs-00000562',
        '00004867-educs-00000074', '00004891-educs-00000591', '00004919-educs-00000645',
        '00005034-educs-00000341', '00005543-educs-00000116', '00014032-educs-00000361',
        '00014094-educs-00000865', '00107946-educs-00000681', '10002745-educs-00001215',
        '10002846-educs-00000585', '10003611-educs-00001236',
    ]),
    ('educs-eval-ipa_100', 'EduCS-eval-IPA', 'educs_ipa_100.lst', 'zh', [
        '00004504-ipa-00000172', '00004569-ipa-00000604', '00004673-ipa-00000198',
        '00004696-ipa-00000026', '00004885-ipa-00000141', '00004938-ipa-00000539',
        '00005084-ipa-00000027', '00005142-ipa-00000055', '00005474-ipa-00000041',
        '00017801-ipa-00000640', '10002753-ipa-00000451', '10002858-ipa-00000177',
        '10002899-ipa-00000375', '10003502-ipa-00000555', '10004392-ipa-00000291',
    ]),
    ('seedtts_zh', 'SeedTTS-zh', 'meta.lst', 'zh', [
        '00004527-00000109', '00004532-00000040', '00004658-00000080',
        '00005067-00000090', '00005419-00000043',
    ]),
    ('seedtts_en', 'SeedTTS-en', 'meta.lst', 'en', [
        'common_voice_en_125386-common_voice_en_125389',
        'common_voice_en_17281385-common_voice_en_17281386',
        'common_voice_en_18757805-common_voice_en_18757804',
        'common_voice_en_20660224-common_voice_en_20660228',
        'common_voice_en_32377071-common_voice_en_32377072',
    ]),
]
# The comparison pack uses a separate official dots.tts-soar run for EduCS-eval.
FAMILIES = [
    ('CosyVoice3', [('Official', 'cv3__official'), ('+ TALCS', 'cv3__talcs_only_case_e0'),
                    ('+ EduCS-sub', 'cv3__educs_555_accum3_e0'), ('+ EduCS', 'cv3__educs_only_accum3_e0')]),
    ('dots.tts-soar', [('Official', 'dt__official'), ('Official', 'dt__official_r2'),
                       ('+ TALCS', 'dt__talcs_case_1700'), ('+ EduCS-sub', 'dt__educs_555_1200'),
                       ('+ EduCS', 'dt__educs_1300')]),
    ('OmniVoice', [('Official', 'ov__official')]),
    ('MOSS-TTS-Local-Transformer-v1.5', [('Official', 'moss__official')]),
]


def wav_link(relative, label):
    return (f'<a class="synth-wav" href="{escape(relative.as_posix())}" '
            f'aria-label="{escape(label)}">Play WAV</a>')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compare-pack', required=True, type=Path)
    parser.add_argument('--educs-eval', required=True, type=Path)
    parser.add_argument('--seed-eval', required=True, type=Path)
    args = parser.parse_args()

    page = ROOT / 'index.html'
    html = page.read_text(encoding='utf-8')
    if html.count(START) != 1 or html.count(END) != 1:
        raise ValueError('Expected one synthesis section in index.html')
    before, rest = html.split(START)
    _, after = rest.split(END)
    nav = ['<nav class="synth-sets" aria-label="Listening test sets">']
    sections = []
    files = {}
    bundle = Path('assets/audio/synthesis')
    for key, label, manifest_name, lang, ids in SETS:
        source = args.compare_pack / key
        included = {p.name for p in source.iterdir() if p.is_dir()}
        families = [(family, [(variant, k) for variant, k in variants if k in included])
                    for family, variants in FAMILIES]
        known = [k for _, variants in families for _, k in variants]
        expected_count = 5 if key == 'educs-eval-ipa_100' else 8
        if set(known) != included or len(known) != expected_count:
            raise ValueError(f'Unexpected comparison models for {key}: {included}')
        directory = args.seed_eval / lang if manifest_name == 'meta.lst' else args.educs_eval
        rows = {}
        for line in (directory / manifest_name).read_text(encoding='utf-8').splitlines():
            uid, prompt, prompt_path, target = line.split('|', 3)
            if uid in rows:
                raise ValueError(f'Duplicate manifest ID {uid}')
            rows[uid] = (prompt, Path(prompt_path), target)
        set_id = 'set-' + key
        nav.append(f'<a href="#{set_id}">{label} <span>{len(ids)}</span></a>')
        sections.append(f'<section class="synth-set" id="{set_id}" aria-labelledby="heading-{set_id}">')
        sections.append(f'<h3 id="heading-{set_id}">{label}</h3>')
        for uid in ids:
            filename = uid + '.wav'
            prompt, prompt_path, target = rows[uid]
            if prompt_path.parent != Path('prompt-wavs') or not prompt.strip() or not target.strip():
                raise ValueError(f'Invalid reference or synthesis text for {uid}')
            reference = bundle / 'reference' / lang / prompt_path.name
            files[reference] = args.seed_eval / lang / prompt_path
            sections.extend([
                f'<article class="synth-example" id="synth-{uid}" aria-labelledby="name-{uid}">',
                f'<h4 class="synth-filename" id="name-{uid}"><code>{escape(filename)}</code></h4>',
                '<div class="synth-inputs">',
                f'<div><h5>Synthesis text</h5><p class="synth-target" lang="{lang}" translate="no">{escape(target)}</p></div>',
                '<div class="synth-reference"><h5>Reference audio</h5>',
                wav_link(reference, f'Reference for {filename}'),
                f'<h6>Reference transcript</h6><p class="synth-prompt" lang="{lang}" translate="no">{escape(prompt)}</p></div>',
                '</div><div class="synth-models">',
            ])
            for family, variants in families:
                if not variants:
                    continue
                sections.append(f'<section class="synth-family"><h5>{escape(family)}</h5><ul>')
                for variant, model_key in variants:
                    output = bundle / key / model_key / filename
                    files[output] = source / model_key / filename
                    link = wav_link(output, f'{family} {variant}, {filename}')
                    sections.append(f'<li><span>{escape(variant)}</span>{link}</li>')
                sections.append('</ul></section>')
            sections.append('</div></article>')
        sections.append('</section>')
    for src in files.values():
        if not src.is_file():
            raise FileNotFoundError(src)
    for dst, src in files.items():
        (ROOT / dst).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, ROOT / dst)
    markup = '\n'.join(nav + ['</nav>'] + sections)
    page.write_text(before + START + '\n' + markup + '\n        ' + END + after, encoding='utf-8')
    print(f'Bundled {len(files)} WAVs for {sum(len(s[-1]) for s in SETS)} selected examples.')


if __name__ == '__main__':
    main()
