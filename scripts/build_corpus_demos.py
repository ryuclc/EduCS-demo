#!/usr/bin/env python3
"""Copy selected source WAVs and render verbatim corpus transcripts (stdlib only)."""
import argparse
import hashlib
import html
import json
from pathlib import Path
import re
import shutil
import unicodedata
import wave

START = '<!-- CORPUS_DEMOS:START -->'
END = '<!-- CORPUS_DEMOS:END -->'
SAMPLES = [
    dict(slug='paper-example', stem='Ct696ri5-01-008', part='part3_100h', speaker_id='educs_005',
         title='Letter sequence, whole words, and isolated sounds',
         tags=['Paper example · Fig. 2b', 'Spelling', 'IPA', 'English dialogue', 'Punctuation'],
         note='Listen for U R E, the complete word sure, and the separately demonstrated /ʊə/ and /ʃ/. Letter names and words retain their spelling; the isolated sound demonstrations use IPA.'),
    dict(slug='letter-names', stem='Il32ry82-01-000', part='part5_100h', speaker_id='educs_007',
         title='Letter names versus isolated sounds',
         tags=['Letter names', 'IPA', 'Spelling', 'Punctuation'],
         note='The transcript distinguishes the repeated letter name W from /w/, then combines an O R explanation, /ɜː/, the letter D, /d/, and the word word.'),
    dict(slug='natural-switching', stem='5QQSV4jE-00-014', part='part1_100h', speaker_id='educs_009',
         title='Natural Chinese–English code-switching',
         tags=['Natural code-switching', 'English questions', 'No IPA'],
         note='English questions surround a Chinese explanation of the time. The transcript contains no IPA: ordinary English words are not automatically converted to phonetic notation.'),
    dict(slug='spelling-contrast', stem='1M9JPv0u-01-017', part='part0_100h', speaker_id='educs_002',
         title='Spelling contrast: beard and bread',
         tags=['Spelling', 'IPA', 'English instruction'],
         note='A separate /ɪə/ demonstration is followed by B E A R D, a beard/bread spelling contrast, and the instruction “Pay attention to the spellings.”'),
    dict(slug='long-vowels', stem='zZ9KV9TZ-02-004', part='part16_46h', speaker_id='educs_012',
         title='Long vowels inside sentence examples',
         tags=['English sentences', 'Letter sequences', 'IPA'],
         note='“I’m at the door” and “Mom is making a call” are kept as words. The separate pronunciation explanations use /ɔː/ and refer to O O R and A.'),
    dict(slug='letter-z', stem='g8ta3yOo-03-003', part='part11_100h', speaker_id='educs_006',
         title='A letter name and its sound: Z',
         tags=['Letter names', 'IPA', 'English interaction'],
         note='An English call-and-response prompt repeats the letter Z, then switches to Chinese to introduce the sound /z/.'),
    dict(slug='letters-and-phonemes', stem='8ZiIZdFa-00-004', part='part2_100h', speaker_id='educs_019',
         title='Letters, initial sounds, and a / an',
         tags=['Grammar explanation', 'English words', 'IPA', 'Punctuation'],
         note='The teacher contrasts written letters R and A with the initial sounds /r/ and /æ/, using rabbit and apple to explain a and an.'),
    dict(slug='letter-c', stem='tBhZSvI3-00-014', part='part14_100h', speaker_id='educs_021',
         title='Sound blending and a letter-name correction',
         tags=['Sound blending', 'Letter names', 'IPA', 'Quotation marks'],
         note='A /bæ/ + /g/ explanation leads to bag, followed by a correction of the letter name C. The quoted forms are retained exactly as annotated.'),
    dict(slug='speech-example', stem='64RvewuQ-03-006', part='part1_100h', speaker_id='educs_008',
         title='A sound contrast followed by a quoted sentence',
         tags=['Sound contrast', 'Chinese explanation', 'IPA', 'English dialogue', 'Punctuation'],
         note='The C H explanation contrasts /k/ and /tʃ/ before speech and speak, then gives a Chinese explanation and a complete quoted English sentence.'),
    dict(slug='reduced-vowels', stem='uw8o7BcP-00-006', part='part15_100h', speaker_id='educs_004',
         title='Reduced-vowel contrasts in familiar words',
         tags=['Vowel contrast', 'English words', 'Letter references', 'IPA'],
         note='The examples about and family are written as words, while the pronunciation explanation contrasts /ə/ with /æ/ and /ɪ/.'),
    dict(slug='linking-there-is', stem='PgyQfgb6-02-015', part='part6_100h', speaker_id='educs_011',
         title='Linking words in “there is”',
         tags=['Connected speech', 'English sentence', 'IPA'],
         note='Listen to “There is a book under it”, then to the teacher joining /r/ and /ɪ/ as /rɪ/ across the two words.'),
]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def highlight(text):
    """Add markup only; stripping spans must recover the exact source text."""
    parts = re.split(r'(/[^/\n]+/|[A-Za-z]+(?:[\u0027\u2019][A-Za-z]+)*)', text)
    out = []
    for part in parts:
        if not part:
            continue
        if re.fullmatch(r'/[^/\n]+/', part):
            out.append(f'<span class="token-ipa" translate="no">{html.escape(part)}</span>')
        elif re.fullmatch(r'[A-Za-z]+(?:[\u0027\u2019][A-Za-z]+)*', part):
            out.append(f'<span class="token-english" lang="en">{html.escape(part)}</span>')
        else:
            for char in part:
                escaped = html.escape(char)
                out.append(f'<span class="token-punctuation">{escaped}</span>'
                           if unicodedata.category(char).startswith('P') else escaped)
    return ''.join(out)


def render(sample):
    esc = html.escape
    slug = sample['slug']
    duration = f"{sample['duration_seconds']:.3f}".rstrip('0').rstrip('.')
    tags = ''.join(f'<li>{esc(tag)}</li>' for tag in sample['tags'])
    featured = ' corpus-card-featured' if slug == 'paper-example' else ''
    legend = '''
            <ul class="annotation-legend" aria-label="Transcript color legend">
              <li class="token-english">English words &amp; letters</li>
              <li class="token-ipa">IPA</li>
              <li class="token-punctuation">Punctuation</li>
            </ul>''' if featured else ''
    return f'''          <article class="corpus-card{featured}" id="sample-{slug}" aria-labelledby="title-{slug}">
            <div class="corpus-card-heading">
              <div><p class="corpus-speaker">Speaker <code>{esc(sample['speaker_id'])}</code></p><h3 id="title-{slug}">{esc(sample['title'])}</h3></div>
              <span class="corpus-duration">{duration} s</span>
            </div>
            <ul class="corpus-tags" aria-label="Features in this recording">{tags}</ul>
            <audio controls preload="metadata" src="{esc(sample['audio_url'])}" aria-label="Original recording: {esc(sample['title'])}" aria-describedby="note-{slug}">Your browser does not support embedded audio. Use the WAV download link below.</audio>
            <div class="corpus-audio-meta"><span>Source WAV · 24 kHz · mono</span><a href="{esc(sample['audio_url'])}" download>Download WAV</a></div>
            <p class="audio-error" role="status" hidden>Audio could not be loaded. Try the WAV download link, or reload this page.</p>
            <p class="corpus-listen-note" id="note-{slug}">{esc(sample['note'])}</p>
            <h4>Full training transcript</h4>{legend}
            <p class="full-transcript" lang="zh-CN" translate="no" data-sample-id="{esc(sample['id'])}">{highlight(sample['text'])}</p>
            <p class="corpus-id">Sample ID <code>{esc(sample['id'])}</code></p>
          </article>'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-root', required=True, type=Path)
    parser.add_argument('--speaker-map', required=True, type=Path)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[1]
    speaker_map = json.loads(args.speaker_map.read_text(encoding='utf-8'))
    targets = {item['stem'] for item in SAMPLES}
    records = {}
    for part in sorted({item['part'] for item in SAMPLES}):
        manifest = args.source_root / part / '3_wav_24k_sub_gemini_checked.jsonl'
        for line_number, line in enumerate(manifest.open(encoding='utf-8'), 1):
            row = json.loads(line)
            stem = Path(row['wav_path']).stem
            if stem in targets:
                if stem in records:
                    raise ValueError(f'Duplicate sample: {stem}')
                records[stem] = (part, line_number, row)

    selected = []
    originals = []
    for spec in SAMPLES:
        part, line_number, row = records[spec['stem']]
        assert part == spec['part']
        assert speaker_map[row['speaker']] == spec['speaker_id']
        original = args.source_root / part / '2_wav_24k_sub' / (spec['stem'] + '.wav')
        audio = original.read_bytes()
        with wave.open(str(original), 'rb') as wav:
            assert (wav.getframerate(), wav.getnchannels(), wav.getsampwidth(), wav.getcomptype()) == (24000, 1, 2, 'NONE')
            frames = wav.getnframes()
            assert len(wav.readframes(frames)) == frames * 2
        text = row['gemini_checked_text']
        assert isinstance(text, str) and text
        assert abs(frames / 24000 - float(row['duration'])) <= 1 / 24000 + 1e-9
        selected.append({
            **{key: value for key, value in spec.items() if key not in ('part', 'stem')},
            'id': 'educs_batch1/' + spec['stem'],
            'audio_url': 'assets/audio/corpus/' + original.name,
            'text': text, 'duration_seconds': frames / 24000,
            'sample_rate': 24000, 'channels': 1, 'sample_width_bytes': 2,
            'frames': frames, 'file_size_bytes': len(audio),
            'audio_sha256': digest(audio), 'text_sha256': digest(text.encode('utf-8')),
            'source_wav_relative': original.relative_to(args.source_root).as_posix(),
            'source_manifest_relative': part + '/3_wav_24k_sub_gemini_checked.jsonl',
            'source_manifest_line': line_number,
            'ipa_spans': list(dict.fromkeys(re.findall(r'/[^/\n]+/', text))),
        })
        originals.append(original)
    assert len(selected) == len({sample['id'] for sample in selected}) == len(SAMPLES)
    assert len({sample['speaker_id'] for sample in selected}) == len(SAMPLES)
    page_path = repo / 'index.html'
    page = page_path.read_text(encoding='utf-8')
    assert page.count(START) == page.count(END) == 1
    before, rest = page.split(START)
    _, after = rest.split(END)
    for sample, original in zip(selected, originals):
        destination = repo / sample['audio_url']
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(original, destination)
        assert digest(destination.read_bytes()) == sample['audio_sha256']
    data = {
        'schema_version': 1,
        'source_kind': 'Existing source WAV segments; not synthetic audio or decoded Parquet audio.',
        'audio_processing': 'Byte-for-byte copies; no additional cutting, concatenation, normalization, resampling, or re-encoding.',
        'transcript_processing': 'Verbatim gemini_checked_text; HTML colors change presentation only.',
        'speaker_labels': 'Stable labels from the supplied EduCS speaker map; no speaker-disjoint evaluation claim.',
        'recording_count': len(selected), 'speaker_count': len({s['speaker_id'] for s in selected}),
        'total_duration_seconds': sum(s['frames'] for s in selected) / 24000,
        'total_file_bytes': sum(s['file_size_bytes'] for s in selected),
        'samples': selected,
    }
    data_path = repo / 'assets/data/corpus_samples.json'
    data_path.parent.mkdir(parents=True, exist_ok=True)
    data_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    page_path.write_text(before + START + '\n' + '\n\n'.join(map(render, selected)) + '\n          ' + END + after, encoding='utf-8')
    print(json.dumps({key: data[key] for key in ('recording_count', 'speaker_count', 'total_duration_seconds', 'total_file_bytes')}, indent=2))


if __name__ == '__main__':
    main()
