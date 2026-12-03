#!/usr/bin/env python3
"""Check static demo assets; optionally compare each file/text to the source dataset."""
import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import urlsplit, unquote
import wave


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.hrefs = []
        self.assets = []
        self.audios = []
        self.transcripts = {}
        self.current = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if 'href' in attrs:
            self.hrefs.append(attrs['href'])
        if tag in ('link', 'script'):
            self.assets.append(attrs.get('href') or attrs.get('src'))
        if tag == 'audio':
            assert 'controls' in attrs and 'autoplay' not in attrs
            self.audios.append(attrs['src'])
        if tag == 'p' and 'data-sample-id' in attrs:
            self.current = attrs['data-sample-id']
            assert self.current not in self.transcripts
            self.transcripts[self.current] = ''
        if tag == 'a' and attrs.get('target') == '_blank':
            assert {'noopener', 'noreferrer'} <= set(attrs.get('rel', '').split())

    def handle_data(self, data):
        if self.current is not None:
            self.transcripts[self.current] += data

    def handle_endtag(self, tag):
        if tag == 'p':
            self.current = None


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-root', type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    data = json.loads((root / 'assets/data/corpus_samples.json').read_text(encoding='utf-8'))
    page = Page()
    page.feed((root / 'index.html').read_text(encoding='utf-8'))
    assert len(page.ids) == len(set(page.ids)), 'Duplicate HTML IDs'
    samples = data['samples']
    assert len(samples) == data['recording_count'] == len(page.audios) == len(page.transcripts) == 11
    assert len({sample['speaker_id'] for sample in samples}) == data['speaker_count'] == len(samples)
    for href in page.hrefs:
        parsed = urlsplit(href)
        if href.startswith('#'):
            assert unquote(parsed.fragment) in page.ids, href
        elif not parsed.scheme and parsed.path:
            assert (root / unquote(parsed.path)).is_file(), href
    for asset in page.assets:
        assert asset and (root / unquote(urlsplit(asset).path)).is_file(), asset
    source_rows = {}
    if args.source_root:
        for name in {sample['source_manifest_relative'] for sample in samples}:
            wanted = {sample['source_manifest_line'] for sample in samples if sample['source_manifest_relative'] == name}
            with (args.source_root / name).open(encoding='utf-8') as handle:
                for line_number, line in enumerate(handle, 1):
                    if line_number in wanted:
                        source_rows[(name, line_number)] = json.loads(line)
    frames = 0
    total_bytes = 0
    for sample in samples:
        audio = root / sample['audio_url']
        content = audio.read_bytes()
        assert sample['audio_url'] in page.audios
        assert sha256(content) == sample['audio_sha256']
        assert len(content) == sample['file_size_bytes']
        assert sha256(sample['text'].encode('utf-8')) == sample['text_sha256']
        assert page.transcripts[sample['id']] == sample['text'], sample['id']
        with wave.open(str(audio), 'rb') as wav:
            assert wav.getframerate() == sample['sample_rate'] == 24000
            assert wav.getnchannels() == sample['channels'] == 1
            assert wav.getsampwidth() == sample['sample_width_bytes'] == 2
            assert wav.getnframes() == sample['frames']
            assert len(wav.readframes(wav.getnframes())) == sample['frames'] * 2
            assert abs(wav.getnframes() / wav.getframerate() - sample['duration_seconds']) < 1e-10
        if args.source_root:
            assert (args.source_root / sample['source_wav_relative']).read_bytes() == content
            source = source_rows[(sample['source_manifest_relative'], sample['source_manifest_line'])]
            assert Path(source['wav_path']).stem == sample['id'].split('/')[-1]
            assert source['gemini_checked_text'] == sample['text']
        frames += sample['frames']
        total_bytes += len(content)
    assert frames / 24000 == data['total_duration_seconds']
    assert total_bytes == data['total_file_bytes']
    assert samples[0]['id'] == 'educs_batch1/Ct696ri5-01-008' and samples[0]['duration_seconds'] == 26.83
    assert samples[0]['ipa_spans'] == ['/ʊə/', '/ʃ/']
    assert samples[2]['slug'] == 'natural-switching' and not samples[2]['ipa_spans']
    print(json.dumps({
        'recordings': len(samples), 'speakers': data['speaker_count'],
        'total_duration_seconds': data['total_duration_seconds'], 'total_file_bytes': total_bytes,
        'all_audio_hashes_match': True, 'all_html_transcripts_verbatim': True,
        'original_source_comparison': bool(args.source_root),
        'links_and_assets_exist': True,
    }, indent=2))


if __name__ == '__main__':
    main()
