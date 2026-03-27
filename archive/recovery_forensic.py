import os, json, hashlib, shutil, re
from pathlib import Path
from difflib import SequenceMatcher
from datetime import datetime, timezone

ROOT = Path('/workspace/NovelWriterv2')
OLD_ROOT = ROOT / 'oldsourcematerial'
OUT = ROOT / 'recovery_pass'

EXCLUDE_DIRS = {'.git', 'oldsourcematerial', 'recovery_pass', '__pycache__', '.venv', 'node_modules', 'dist', 'build'}
TEXT_EXTS = {'.md', '.txt', '.json', '.yaml', '.yml', '.py', '.ts', '.tsx', '.js', '.jsx', '.html', '.css', '.scss', '.toml', '.ini', '.cfg', '.csv', '.rst', '.sql', '.sh'}
PRIORITY_TERMS = [
    'workflow','spec','schema','qa','governance','style','genre','research','continuity','revision',
    'template','rubric','agent','export','manifest','policy','checklist','pack','bundle','contract'
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def is_probably_text(data: bytes, ext: str) -> bool:
    if ext.lower() in TEXT_EXTS:
        return True
    if b'\x00' in data[:4096]:
        return False
    try:
        data[:8192].decode('utf-8')
        return True
    except Exception:
        return False


def read_file(path: Path):
    b = path.read_bytes()
    ext = path.suffix.lower()
    texty = is_probably_text(b, ext)
    txt = None
    if texty:
        txt = b.decode('utf-8', errors='ignore')
    return b, txt, texty


def norm_text(s: str) -> str:
    s = s.replace('\r\n', '\n').replace('\r', '\n')
    s = re.sub(r'[ \t]+', ' ', s)
    s = re.sub(r'\n{3,}', '\n\n', s)
    return s.strip()


def text_similarity(a: str, b: str) -> float:
    if not a or not b:
        return 0.0
    a_n = norm_text(a)[:20000]
    b_n = norm_text(b)[:20000]
    if not a_n or not b_n:
        return 0.0
    return SequenceMatcher(None, a_n, b_n).ratio()


def sim(a: str, b: str) -> float:
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def safe_copy(src: Path, dst_root: Path, rel_path: str, allow_binary: bool = False):
    dst = dst_root / rel_path
    dst.parent.mkdir(parents=True, exist_ok=True)
    data = src.read_bytes()
    texty = is_probably_text(data, src.suffix.lower())
    if texty or allow_binary:
        shutil.copy2(src, dst)
        return 'copied'
    pointer = dst.with_suffix(dst.suffix + '.pointer.md') if dst.suffix else dst.with_name(dst.name + '.pointer.md')
    pointer.parent.mkdir(parents=True, exist_ok=True)
    pointer.write_text(
        f"# Binary File Pointer\n\n- Original file: `{src.as_posix()}`\n- Reason not copied: binary asset omitted from recovery commit to keep PR text-only and reviewable.\n",
        encoding='utf-8'
    )
    return 'pointer'


def paragraphs(text: str):
    parts = re.split(r'\n\s*\n', text)
    cleaned = []
    for p in parts:
        t = p.strip()
        if len(t) >= 120 or (t.count('\n') >= 2 and ('- ' in t or '* ' in t)):
            cleaned.append(t)
    return cleaned


def high_value_score(path: str, unique_chars: int, classification: str) -> int:
    p = path.lower()
    score = 0
    for t in PRIORITY_TERMS:
        if t in p:
            score += 8
    score += min(unique_chars // 200, 30)
    if classification == 'entirely_new_files':
        score += 15
    if classification == 'present_but_not_identical_files':
        score += 8
    return score


if OUT.exists():
    shutil.rmtree(OUT)

for sub in [
    'entirely_new_files', 'identical_files', 'present_but_not_identical_files', 'unmatched_or_uncertain_files',
    'diff_analysis', 'materially_richer_old_versions', 'final_recovered/new_full_files', 'final_recovered/selected_extracts'
]:
    (OUT / sub).mkdir(parents=True, exist_ok=True)

old_files = sorted([p for p in OLD_ROOT.rglob('*') if p.is_file()])
live_files = []
for p in ROOT.rglob('*'):
    if not p.is_file():
        continue
    parts = set(p.relative_to(ROOT).parts)
    if parts & EXCLUDE_DIRS:
        continue
    live_files.append(p)

live_meta = {}
hash_to_live = {}
wnorm_hash_to_live = {}
base_index = {}
stem_index = {}

for p in live_files:
    b, txt, texty = read_file(p)
    h = sha256_bytes(b)
    live_meta[p] = {'hash': h, 'text': txt, 'texty': texty}
    hash_to_live.setdefault(h, []).append(p)
    base_index.setdefault(p.name.lower(), []).append(p)
    stem_index.setdefault(p.stem.lower(), []).append(p)
    if txt is not None:
        nh = sha256_bytes(norm_text(txt).encode('utf-8'))
        wnorm_hash_to_live.setdefault(nh, []).append(p)

pass1 = []
copy_stats = {'copied':0,'pointer':0}

for old in old_files:
    b, otxt, otexty = read_file(old)
    oh = sha256_bytes(b)
    old_rel = rel(old)
    base = old.name.lower()
    stem = old.stem.lower()

    matched = None
    classification = None
    conf = 0.0
    rationale = ''

    if oh in hash_to_live:
        matched = rel(hash_to_live[oh][0])
        classification = 'identical_files'
        conf = 1.0
        rationale = 'Exact content hash match.'
    elif otxt is not None:
        onh = sha256_bytes(norm_text(otxt).encode('utf-8'))
        if onh in wnorm_hash_to_live:
            matched = rel(wnorm_hash_to_live[onh][0])
            classification = 'identical_files'
            conf = 0.96
            rationale = 'Equivalent normalized text (format-only differences).'

    if classification is None:
        candidates = set(base_index.get(base, [])) | set(stem_index.get(stem, []))
        # add filename-similar candidates
        old_rel_live_like = old_rel.replace('oldsourcematerial/', '')
        if not candidates:
            # lightweight global path similarity sweep
            scored = []
            for lp in live_files:
                pr = sim(old_rel_live_like, rel(lp))
                if pr > 0.45:
                    scored.append((pr, lp))
            scored.sort(reverse=True, key=lambda x: x[0])
            candidates = set([p for _, p in scored[:30]])

        best = (0.0, None, 0.0, 0.0, 0.0)
        for c in candidates:
            c_rel = rel(c)
            path_sim = sim(old_rel_live_like, c_rel)
            name_sim = sim(base, c.name.lower())
            ctxt = live_meta[c]['text']
            cont_sim = text_similarity(otxt or '', ctxt or '') if (otexty and live_meta[c]['texty']) else (1.0 if oh == live_meta[c]['hash'] else 0.0)
            total = 0.35 * path_sim + 0.25 * name_sim + 0.40 * cont_sim
            if total > best[0]:
                best = (total, c, path_sim, name_sim, cont_sim)

        total, c, p_sim, n_sim, co_sim = best
        if c is not None:
            matched = rel(c)
            conf = round(total, 3)
            if total >= 0.78:
                classification = 'present_but_not_identical_files'
                rationale = f'Likely counterpart via path/name/content similarity (path={p_sim:.2f}, name={n_sim:.2f}, content={co_sim:.2f}).'
            elif total >= 0.58:
                classification = 'unmatched_or_uncertain_files'
                rationale = f'Possible counterpart but uncertain (path={p_sim:.2f}, name={n_sim:.2f}, content={co_sim:.2f}).'
            else:
                classification = 'entirely_new_files'
                matched = None
                conf = round(1.0 - total, 3)
                rationale = 'No meaningful counterpart found after similarity sweep.'
        else:
            classification = 'entirely_new_files'
            conf = 0.7
            rationale = 'No candidate counterpart discovered.'

    pass1.append({
        'old_file_path': old_rel,
        'matched_live_file_path': matched,
        'classification': classification,
        'confidence': conf,
        'rationale': rationale,
    })

    result = safe_copy(old, OUT / classification, old.relative_to(OLD_ROOT).as_posix())
    copy_stats[result] += 1

pass1_counts = {}
for e in pass1:
    pass1_counts[e['classification']] = pass1_counts.get(e['classification'], 0) + 1

(OUT / 'pass1_manifest.json').write_text(json.dumps({
    'generated_at': datetime.now(timezone.utc).isoformat(),
    'total_old_files': len(old_files),
    'counts': pass1_counts,
    'entries': pass1,
}, indent=2), encoding='utf-8')

(OUT / 'pass1_summary.md').write_text(
    '# Pass 1 Summary\n\n'
    f'- Total old files processed: **{len(old_files)}**\n'
    f"- Entirely new files: **{pass1_counts.get('entirely_new_files',0)}**\n"
    f"- Identical files: **{pass1_counts.get('identical_files',0)}**\n"
    f"- Present but not identical: **{pass1_counts.get('present_but_not_identical_files',0)}**\n"
    f"- Unmatched or uncertain: **{pass1_counts.get('unmatched_or_uncertain_files',0)}**\n\n"
    'See `pass1_manifest.json` for per-file mapping, confidence, and rationale.\n',
    encoding='utf-8'
)

# PASS 2
p2_entries = []
rich_count = 0
for e in pass1:
    if e['classification'] not in {'present_but_not_identical_files', 'unmatched_or_uncertain_files'}:
        continue
    old = ROOT / e['old_file_path']
    live = ROOT / e['matched_live_file_path'] if e.get('matched_live_file_path') else None
    ob, otxt, otexty = read_file(old)
    ltxt = ''
    if live and live.exists():
        _, ltxt, _ = read_file(live)
    ot = otxt or ''
    lt = ltxt or ''

    sim_score = text_similarity(ot, lt)
    old_len = len(norm_text(ot))
    live_len = len(norm_text(lt))

    old_paras = paragraphs(ot)
    live_norm = norm_text(lt)
    unique = [p for p in old_paras if norm_text(p) not in live_norm]
    unique_chars = sum(len(u) for u in unique)

    if unique_chars < 80:
        action = 'ignore'
        meaning = False
        rationale = 'Differences appear cosmetic/minor.'
    elif sim_score < 0.35 and old_len > 200:
        action = 'preserve_full_file'
        meaning = True
        rationale = 'Low similarity with substantial old content; preserve full legacy file.'
    elif old_len > 0 and unique_chars / max(old_len,1) > 0.35:
        action = 'preserve_full_file'
        meaning = True
        rationale = 'Large proportion of old content appears unique.'
    else:
        action = 'preserve_extracts'
        meaning = True
        rationale = 'Partially overlapping file with meaningful unique sections.'

    richer = old_len > (live_len * 1.25) and unique_chars > 200
    if richer:
        rich_count += 1
        result = safe_copy(old, OUT / 'materially_richer_old_versions', old.relative_to(OLD_ROOT).as_posix())
        copy_stats[result] += 1

    analysis_md = OUT / 'diff_analysis' / f"{old.relative_to(OLD_ROOT).as_posix().replace('/','__')}.md"
    analysis_md.parent.mkdir(parents=True, exist_ok=True)
    analysis_md.write_text(
        f"# Diff Analysis\n\n"
        f"- Old file: `{e['old_file_path']}`\n"
        f"- Live match: `{e.get('matched_live_file_path')}`\n"
        f"- Text similarity: `{sim_score:.3f}`\n"
        f"- Old normalized length: `{old_len}`\n"
        f"- Live normalized length: `{live_len}`\n"
        f"- Unique old paragraphs: `{len(unique)}`\n"
        f"- Unique old chars: `{unique_chars}`\n"
        f"- Materially richer old version: `{richer}`\n"
        f"- Decision: `{action}`\n"
        f"- Rationale: {rationale}\n",
        encoding='utf-8'
    )

    p2_entries.append({
        'old_file_path': e['old_file_path'],
        'live_file_path': e.get('matched_live_file_path'),
        'similarity_assessment': round(sim_score, 3),
        'old_length': old_len,
        'live_length': live_len,
        'unique_old_paragraphs': len(unique),
        'unique_old_chars': unique_chars,
        'materially_richer_old': richer,
        'contains_meaningful_new_material': meaning,
        'recommended_action': action,
        'rationale': rationale,
        'unique_paragraphs_preview': unique[:5],
    })

(OUT / 'pass2_manifest.json').write_text(json.dumps({
    'generated_at': datetime.now(timezone.utc).isoformat(),
    'analyzed_files': len(p2_entries),
    'materially_richer_old_versions': rich_count,
    'entries': p2_entries,
}, indent=2), encoding='utf-8')

p2_counts = {}
for x in p2_entries:
    p2_counts[x['recommended_action']] = p2_counts.get(x['recommended_action'], 0) + 1

(OUT / 'pass2_summary.md').write_text(
    '# Pass 2 Summary\n\n'
    f"- Files analyzed (present/not-identical + uncertain): **{len(p2_entries)}**\n"
    f"- Preserve full file: **{p2_counts.get('preserve_full_file',0)}**\n"
    f"- Preserve extracts: **{p2_counts.get('preserve_extracts',0)}**\n"
    f"- Ignore: **{p2_counts.get('ignore',0)}**\n"
    f"- Materially richer old versions: **{rich_count}**\n\n"
    'See `pass2_manifest.json` and `diff_analysis/` for per-file details.\n',
    encoding='utf-8'
)

# PASS 3
final_new_full = []
selected_extracts = []
not_preserved = []

# Entirely new files worth preserving heuristic
for e in pass1:
    if e['classification'] != 'entirely_new_files':
        continue
    old = ROOT / e['old_file_path']
    size = old.stat().st_size
    low_value = old.suffix.lower() in {'.log', '.tmp', '.lock'} or size < 20
    if low_value:
        not_preserved.append({'old_file_path': e['old_file_path'], 'reason': 'Likely noise/trivial artifact.'})
        continue
    result = safe_copy(old, OUT / 'final_recovered/new_full_files', old.relative_to(OLD_ROOT).as_posix())
    copy_stats[result] += 1
    final_new_full.append({'old_file_path': e['old_file_path'], 'source_classification': 'entirely_new_files'})

# Add pass2 preserve_full / extracts
for p in p2_entries:
    old = ROOT / p['old_file_path']
    if p['recommended_action'] == 'preserve_full_file' and p['contains_meaningful_new_material']:
        result = safe_copy(old, OUT / 'final_recovered/new_full_files', old.relative_to(OLD_ROOT).as_posix())
        copy_stats[result] += 1
        final_new_full.append({'old_file_path': p['old_file_path'], 'source_classification': 'present_or_uncertain_preserve_full'})
    elif p['recommended_action'] == 'preserve_extracts' and p['contains_meaningful_new_material']:
        _, otxt, _ = read_file(old)
        live = ROOT / p['live_file_path'] if p.get('live_file_path') else None
        ltxt = ''
        if live and live.exists():
            _, ltxt, _ = read_file(live)
        uniq = [u for u in paragraphs(otxt or '') if norm_text(u) not in norm_text(ltxt or '')][:12]
        if not uniq:
            continue
        extract_path = OUT / 'final_recovered/selected_extracts' / f"{old.relative_to(OLD_ROOT).as_posix().replace('/','__')}.md"
        extract_path.parent.mkdir(parents=True, exist_ok=True)
        suggested = p['live_file_path'] if p.get('live_file_path') else 'TBD: map to closest domain doc'
        body = [
            '# Recovered Extract',
            '',
            f"- Source old file: `{p['old_file_path']}`",
            f"- Matching live file: `{p.get('live_file_path')}`",
            f"- Why this matters: {p['rationale']}",
            f"- Suggested integration point: `{suggested}`",
            '',
            '## Extracted Material',
            ''
        ]
        for i, u in enumerate(uniq, 1):
            body += [f"### Extract {i}", '', u, '']
        extract_path.write_text('\n'.join(body), encoding='utf-8')
        selected_extracts.append({
            'source_old_file': p['old_file_path'],
            'matching_live_file': p.get('live_file_path'),
            'extract_file': rel(extract_path),
            'unique_chars': p['unique_old_chars'],
            'reason': p['rationale'],
        })

# dedupe final_new_full
seen = set(); deduped=[]
for x in final_new_full:
    if x['old_file_path'] in seen:
        continue
    seen.add(x['old_file_path'])
    deduped.append(x)
final_new_full = deduped

# high-value ranking
hv_items = []
uniq_map = {p['old_file_path']: p.get('unique_old_chars', 0) for p in p2_entries}
for e in pass1:
    if e['classification'] == 'identical_files':
        continue
    uc = uniq_map.get(e['old_file_path'], 0)
    score = high_value_score(e['old_file_path'], uc, e['classification'])
    hv_items.append({
        'old_file_path': e['old_file_path'],
        'classification': e['classification'],
        'matched_live_file_path': e.get('matched_live_file_path'),
        'score': score,
        'unique_old_chars': uc,
    })
hv_items.sort(key=lambda x: x['score'], reverse=True)

recovery_manifest = {
    'generated_at': datetime.now(timezone.utc).isoformat(),
    'total_old_files_processed': len(old_files),
    'pass1_counts': pass1_counts,
    'pass2_counts': p2_counts,
    'files_with_meaningful_recovered_content': len(final_new_full) + len(selected_extracts),
    'new_full_files_count': len(final_new_full),
    'selected_extracts_count': len(selected_extracts),
    'entirely_new_preserved': final_new_full,
    'selected_extracts': selected_extracts,
    'not_preserved': not_preserved,
    'top_20_high_value_items': hv_items[:20],
    'copy_stats': copy_stats,
    'most_compressed_or_lost_candidates': [
        x for x in sorted(
            [
                {
                    'old_file_path': p['old_file_path'],
                    'live_file_path': p.get('live_file_path'),
                    'old_length': p['old_length'],
                    'live_length': p['live_length'],
                    'unique_old_chars': p['unique_old_chars'],
                    'compression_ratio_live_vs_old': round((p['live_length']/p['old_length']),3) if p['old_length'] else None,
                }
                for p in p2_entries if p['contains_meaningful_new_material'] and p['old_length'] > p['live_length']
            ],
            key=lambda z: (z['unique_old_chars'], z['old_length'] - z['live_length']),
            reverse=True,
        )[:20]
    ],
}

(OUT / 'final_recovered/recovery_manifest.json').write_text(json.dumps(recovery_manifest, indent=2), encoding='utf-8')

index_lines = [
    '# Final Recovery Index',
    '',
    f"- Total old files processed: **{len(old_files)}**",
    f"- Pass 1 counts: `{pass1_counts}`",
    f"- Pass 2 recommended actions: `{p2_counts}`",
    f"- Files with meaningful recovered content: **{recovery_manifest['files_with_meaningful_recovered_content']}**",
    f"- Final recovered full files: **{len(final_new_full)}**",
    f"- Final selected extracts: **{len(selected_extracts)}**",
    '',
    '## Recovery Locations',
    '',
    '- `recovery_pass/entirely_new_files/`',
    '- `recovery_pass/identical_files/`',
    '- `recovery_pass/present_but_not_identical_files/`',
    '- `recovery_pass/unmatched_or_uncertain_files/`',
    '- `recovery_pass/final_recovered/new_full_files/`',
    '- `recovery_pass/final_recovered/selected_extracts/`',
    '',
    '## Top 20 Highest-Value Recovered Candidates',
    '',
]
for i, it in enumerate(hv_items[:20], 1):
    index_lines.append(f"{i}. `{it['old_file_path']}` ({it['classification']}, score={it['score']}, unique_old_chars={it['unique_old_chars']})")

index_lines += ['', '## Most Compressed / Partially Lost Candidates', '']
for i, it in enumerate(recovery_manifest['most_compressed_or_lost_candidates'][:20], 1):
    index_lines.append(
        f"{i}. `{it['old_file_path']}` vs `{it.get('live_file_path')}` "
        f"(old={it['old_length']}, live={it['live_length']}, unique_old_chars={it['unique_old_chars']})"
    )

(OUT / 'final_recovered/RECOVERY_INDEX.md').write_text('\n'.join(index_lines) + '\n', encoding='utf-8')

print('Processed old files:', len(old_files))
print('Pass1 counts:', pass1_counts)
print('Pass2 actions:', p2_counts)
print('Final full files:', len(final_new_full))
print('Selected extracts:', len(selected_extracts))
print('Copy stats:', copy_stats)
