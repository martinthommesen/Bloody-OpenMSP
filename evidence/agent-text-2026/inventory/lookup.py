#!/usr/bin/env python3
"""Offline lookup and verifier for the compact publication package. Stdlib only."""
import argparse, csv, gzip, hashlib, importlib.util, json, re, subprocess, sys
from pathlib import Path
from collections import Counter, defaultdict
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
DATA=HERE/'data'
BASELINE='67b9fd46e713d77bdf59c3c88d0d28a78ed294a8'
FINAL_STATUSES={'enforced','partial','external','retired','gap'}
TEXT_DISPOSITIONS={'retained','removed','rephrased','moved'}
def sha(b): return hashlib.sha256(b).hexdigest()
def read_gz(name):
    with gzip.open(DATA/name,'rt',encoding='utf-8',newline='') as f:
        r=csv.DictReader(f,delimiter='\t'); rows=list(r); return r.fieldnames,rows
def load_split():
    spec=importlib.util.spec_from_file_location('split_rules',HERE/'split_rules.py')
    m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def git_z(repo,args):
    out=subprocess.check_output(['git']+args+['-z'],cwd=repo)
    return {x.decode('utf-8','surrogateescape') for x in out.split(b'\0') if x}
def is_python_cache(p): return p.endswith(('.pyc','.pyo')) or p.startswith('__pycache__/') or '/__pycache__/' in p
def safe_path(p):
    if not p or p.startswith('/') or p.startswith('~') or '\\' in p: return False
    if any(x in p for x in ['://','?','#']) or p.startswith('.git/') or '/.git/' in p: return False
    if any(part in ('..','') for part in p.split('/')): return False
    if any(ord(c)<32 or ord(c)==127 for c in p): return False
    return True
def resolve_ref(ref,repo):
    errs=[]
    if not ref.strip(): return errs
    for part in [x.strip() for x in ref.split(';') if x.strip()]:
        if not safe_path(part.split(':',1)[0]): errs.append(f'unsafe ref {part}'); continue
        m=re.match(r'^([^:]+):(\d+)(?:-(\d+))?$',part)
        if not m: errs.append(f'bad ref syntax {part}'); continue
        p=m.group(1); a=int(m.group(2)); b=int(m.group(3) or m.group(2))
        if p.startswith('evidence/agent-text-2026/'): continue
        fp=repo/p
        try: fp.resolve().relative_to(repo.resolve())
        except Exception: errs.append(f'ref escapes repo {part}'); continue
        if not fp.is_file(): errs.append(f'missing ref file {p}'); continue
        n=len(fp.read_text(errors='replace').splitlines())
        if a<1 or b<a or b>n: errs.append(f'ref line out of range {part}')
    return errs
def norm_text(s): return re.sub(r'\s+',' ',s).strip()
def same_file_relations(base_lines,cls_by_line,cur_text,sr):
    cur_elig=sr.eligible_lines(cur_text.splitlines())
    cur_stmts=[]
    for ln,parts in sorted(cur_elig.items()):
        for i,t in enumerate(parts,1): cur_stmts.append((ln,i,t))
    base_stmts=[]
    for ln,cls in sorted(cls_by_line.items()):
        parts=sr.split_statements(base_lines[ln-1])
        for i,ch in enumerate(cls,1): base_stmts.append((ln,i,ch,parts[i-1]))
    cur_exact=Counter(t for _,_,t in cur_stmts)
    unmatched_cur=Counter(cur_exact)
    unmatched_base=[]; rel={}
    for ln,i,ch,t in base_stmts:
        if unmatched_cur[t]>0:
            unmatched_cur[t]-=1; rel[(ln,i)]='unchanged_verbatim'
        else:
            unmatched_base.append((ln,i,ch,t))
    rem_cur=[]; used_exact=Counter()
    for ln,i,t in cur_stmts:
        if used_exact[t] < (cur_exact[t]-unmatched_cur[t]): used_exact[t]+=1
        else: rem_cur.append(norm_text(t))
    rem_norm=Counter(rem_cur)
    for ln,i,ch,t in unmatched_base:
        nt=norm_text(t)
        if rem_norm[nt]>0:
            rem_norm[nt]-=1; rel[(ln,i)]='unchanged_normalized'
        else:
            rel[(ln,i)]='different'
    line_rel={}
    for ln,i,ch,t in base_stmts:
        parts=cur_elig.get(ln,[])
        line_rel[(ln,i)]='unchanged' if (i<=len(parts) and parts[i-1]==t) else 'changed_or_missing'
    return rel,line_rel
def verify(repo):
    errors=[]; warnings=[]
    man=json.loads((HERE/'manifest.json').read_text())
    # public strict mode: refuse dev/diagnostic/unresolved/gap builds
    if man.get('placeholder'): errors.append('placeholder build refused by public strict verifier')
    if man.get('diagnostic_unresolved_text'): errors.append('diagnostic unresolved-text build refused by public strict verifier')
    if not man.get('final'): errors.append('manifest final is false; public strict verifier requires final build')
    if 'auto_injected_agent_context' in man: errors.append('ambiguous auto_injected_agent_context key present')
    for key in ('claim_coverage','sealed_refs','substantive_judgments','split_rules_limits','baseline_root_prompt'):
        if not isinstance(man.get(key),dict) or not man.get(key): errors.append(f'missing manifest section {key}')
    # data files hashes/sizes
    for name,meta in man['data_files'].items():
        fp=DATA/name
        if not fp.exists(): errors.append(f'missing data {name}'); continue
        gz=fp.read_bytes()
        if len(gz)!=meta['bytes']: errors.append(f'{name}: gzip size {len(gz)} != {meta["bytes"]}')
        if sha(gz)!=meta['sha256']: errors.append(f'{name}: gzip sha mismatch')
        raw=gzip.decompress(gz)
        if len(raw)!=meta['decompressed_bytes'] or sha(raw)!=meta['decompressed_sha256']: errors.append(f'{name}: decompressed metadata mismatch')
    ih=man.get('sources',{}).get('input_sha256',{})
    if ih.get('statement_map')!=man.get('sources',{}).get('statement_map_sha256'): errors.append('input statement map hash mismatch')
    for key,name in [('nonmd_baseline','nonmd-baseline.tsv.gz'),('nonmd_added','nonmd-added.tsv.gz'),('removed_mechanical','removed-mechanical.tsv.gz')]:
        if ih.get(key)!=sha(gzip.decompress((DATA/name).read_bytes())): errors.append(f'input {key} hash mismatch')
    inv=list(csv.DictReader(open(HERE/'inventory.tsv'),delimiter='\t'))
    # statement map + baseline eligibility
    _,map_rows=read_gz('statement-map.tsv.gz'); map_line={}; map_counts=defaultdict(Counter)
    for r in map_rows:
        p=r['path']; ln=int(r['line']); cls=r['classes']
        if (p,ln) in map_line: errors.append(f'duplicate statement map key {p}:{ln}')
        if not cls or any(c not in 'RMJ' for c in cls): errors.append(f'bad classes {p}:{ln}')
        map_line[(p,ln)]=cls
        for c in cls: map_counts[p][c]+=1
    tot={c:sum(v[c] for v in map_counts.values()) for c in 'RMJ'}
    if len(map_rows)!=5223 or len(map_counts)!=177 or sum(tot.values())!=18399 or tot!={'R':9303,'M':4776,'J':4320}: errors.append(f'statement map totals {len(map_rows)} {len(map_counts)} {tot}')
    if sha((DATA/'statement-map.tsv.gz').read_bytes()) and man['sources']['statement_map_sha256']!=sha(gzip.decompress((DATA/'statement-map.tsv.gz').read_bytes())): errors.append('statement map raw hash mismatch')
    br=man.get('baseline_root_prompt',{})
    if br:
        if br.get('path')!='AGENTS.md': errors.append('baseline root path mismatch')
        if br.get('baseline_commit')!=BASELINE: errors.append('baseline root commit mismatch')
        if br.get('baseline_statements')!=sum(map_counts.get('AGENTS.md',Counter()).values()): errors.append('baseline root statement count mismatch')
        if br.get('baseline_classes')!={c:map_counts.get('AGENTS.md',Counter())[c] for c in 'RMJ'}: errors.append('baseline root class counts mismatch')
        if not br.get('scope') or not br.get('not_claimed'): errors.append('baseline root scope/not_claimed missing')
        if br.get('current_matches_baseline') != (br.get('current_sha256')==br.get('baseline_sha256')): errors.append('baseline root current match flag mismatch')
    baseline_paths=set(); added_paths=set()
    if repo.exists():
        baseline_paths=git_z(repo,['ls-tree','-r','--name-only',BASELINE])
        if br:
            try:
                braw=subprocess.check_output(['git','show',f'{BASELINE}:AGENTS.md'],cwd=repo)
                if br.get('baseline_bytes')!=len(braw): errors.append('baseline root bytes mismatch')
                if br.get('baseline_sha256')!=sha(braw): errors.append('baseline root sha mismatch')
                curp=repo/'AGENTS.md'
                if curp.exists():
                    craw=curp.read_bytes()
                    if br.get('current_bytes')!=len(craw) or br.get('current_sha256')!=sha(craw): warnings.append('current root AGENTS.md bytes/content drift since publication snapshot')
                elif br.get('current_bytes')!=0: warnings.append('current root AGENTS.md absent in checkout')
            except Exception:
                errors.append('baseline root file missing at baseline')
        sr=load_split(); tracked_md={p for p in baseline_paths if p.endswith('.md')}
        if set(map_counts)!=tracked_md: errors.append('statement map paths != baseline tracked Markdown')
        for p in sorted(tracked_md):
            text=subprocess.check_output(['git','show',f'{BASELINE}:{p}'],cwd=repo,text=True)
            elig=sr.eligible_lines(text.splitlines())
            lines=[ln for ln,cls in map_line.items() if ln[0]==p]
            if sorted(ln for _,ln in lines)!=sorted(elig.keys()): errors.append(f'{p}: eligible lines mismatch')
            for (pp,ln),cls in map_line.items():
                if pp!=p: continue
                if len(cls)!=len(elig.get(ln,[])): errors.append(f'{p}:{ln}: statement count mismatch')
    # nonmd
    _,nbase=read_gz('nonmd-baseline.tsv.gz'); _,nadd=read_gz('nonmd-added.tsv.gz')
    exp_b=man['sources']['nonmd_baseline']; exp_a=man['sources']['nonmd_added']
    if len(nbase)!=exp_b['rows'] or len({r['source_id'] for r in nbase})!=len(nbase): errors.append('nonmd-baseline count/unique mismatch')
    if len(nadd)!=exp_a['rows'] or len({r['source_id'] for r in nadd})!=len(nadd): errors.append('nonmd-added count/unique mismatch')
    if dict(Counter(r['class'] for r in nbase))!=exp_b['classes']: errors.append('nonmd-baseline class counts')
    if dict(Counter(r['class'] for r in nadd))!=exp_a['classes']: errors.append('nonmd-added class counts')
    cc=man.get('claim_coverage',{})
    if cc.get('baseline_markdown_statements')!=sum(tot.values()) or cc.get('baseline_classes')!=tot: errors.append('claim coverage baseline totals mismatch')
    if cc.get('nonmd_baseline_rows')!=len(nbase) or cc.get('nonmd_added_rows')!=len(nadd): errors.append('claim coverage nonmd totals mismatch')
    _,added_rows=read_gz('added-files.tsv.gz')
    added_paths={r['path'] for r in added_rows}
    exp_added=man['added']
    if len(added_rows)!=exp_added['files'] or sum(int(r['bytes']) for r in added_rows)!=exp_added['total_bytes']: errors.append('added-files manifest mismatch')
    if any(r['path'].startswith('evidence/agent-text-2026/') for r in added_rows): errors.append('generated research path in added-file manifest')
    if 'evidence/agent-text-2026/' in json.dumps(man): errors.append('generated research path in manifest')
    readme_text=(HERE/'README.md').read_text(errors='replace').replace('evidence/agent-text-2026/inventory','')
    if 'evidence/agent-text-2026/' in readme_text: errors.append('generated research path in README')
    for r in inv:
        if r['path'].startswith('evidence/agent-text-2026/'): errors.append('generated research path in inventory')
    for name in ['added-files.tsv.gz','nonmd-baseline.tsv.gz','nonmd-added.tsv.gz','change-comparison.tsv.gz','statement-map.tsv.gz']:
        if b'evidence/agent-text-2026/' in gzip.decompress((DATA/name).read_bytes()): errors.append(f'generated research path in comparable manifest {name}')
    if repo.exists():
        for r in nbase:
            p=r['path']
            if p not in baseline_paths: errors.append(f'nonmd-baseline path not baseline tracked {p}'); continue
            n=len(subprocess.check_output(['git','show',f'{BASELINE}:{p}'],cwd=repo,text=True).splitlines())
            a,b=int(r['line_start']),int(r['line_end'])
            if a<1 or b<a or b>n: errors.append(f'nonmd-baseline line out of range {r["source_id"]}')
            if int(r['stmt_start'])<1 or int(r['stmt_end'])<int(r['stmt_start']): errors.append(f'nonmd-baseline stmt range bad {r["source_id"]}')
        nadd_paths={r['path'] for r in nadd}
        for p in sorted(nadd_paths):
            if p not in baseline_paths and p not in added_paths: errors.append(f'nonmd-added path neither baseline nor added inventory: {p}')
            if not (repo/p).is_file():
                warnings.append(f'nonmd-added path absent in checkout (fresh baseline?): {p}'); continue
            n=len((repo/p).read_text(errors='replace').splitlines())
            for r in nadd:
                if r['path']!=p: continue
                a,b=int(r['line_start']),int(r['line_end'])
                if a<1 or b<a or b>n: errors.append(f'nonmd-added line out of range {r["source_id"]}')
        for r in added_rows:
            p=r['path']
            if not (repo/p).is_file(): errors.append(f'added file missing from comparable checkout: {p}'); continue
            if int(r['bytes'])!=(repo/p).stat().st_size: errors.append(f'added file byte mismatch: {p}')
        # deterministic comparable paths only: Git NUL paths, baseline tree + manifest added paths; transient exclusions by class
        cur_tracked=git_z(repo,['ls-files'])
        cur_untracked=git_z(repo,['ls-files','--others','--exclude-standard'])
        bundle_prefix=None
        try:
            rel=HERE.resolve().relative_to(repo.resolve()).as_posix()
            if rel!='.': bundle_prefix=rel
        except Exception:
            pass
        def excluded(p):
            if p in ('GOAL.md','.blob') or p.startswith('evidence/agent-text-2026/'): return True
            if is_python_cache(p): return True
            if bundle_prefix and (p==bundle_prefix or p.startswith(bundle_prefix+'/')): return True
            return False
        comparable={p for p in (cur_tracked|cur_untracked) if not excluded(p)}
        expected=baseline_paths|set(added_paths)
        for p in sorted(expected-comparable): errors.append(f'missing expected comparable path: {p}')
        for p in sorted(comparable-expected): errors.append(f'unlisted comparable path: {p}')
        fa=man.get('file_accounting',{})
        exp_fa={'baseline_tree_paths':len(baseline_paths),'added_paths':len(added_rows),'comparable_paths':len(expected)}
        for k,v in exp_fa.items():
            if fa.get(k)!=v: errors.append(f'file_accounting {k} mismatch: manifest {fa.get(k)} != {v}')
        for k in ('current_tracked_paths','current_untracked_paths','private_paths_excluded','generated_research_paths_excluded_count','comparable_current_paths','removed_baseline_paths','unexpected_new_paths'):
            if k in fa: errors.append(f'mutable file_accounting key present: {k}')
    # nonmd added path validation against manifest
    nv=man.get('nonmd_added_path_validation',{})
    if nv.get('rows')!=len(nadd) or nv.get('unique_paths')!=len({r['path'] for r in nadd}): errors.append('nonmd-added path validation counts mismatch')
    if nv.get('unlisted_new_paths') or nv.get('missing_paths'): errors.append('nonmd-added path validation reports missing/unlisted paths')
    # supplemental excluded headings (separate from body statements; no overlap/self-counting)
    sh=man.get('supplemental_headings',{})
    hp=HERE/sh.get('file','excluded-headings.tsv')
    if not hp.is_file(): errors.append('missing supplemental headings ledger')
    else:
        hraw=hp.read_bytes()
        if sh.get('sha256')!=sha(hraw): errors.append('supplemental headings sha mismatch')
        hrows=list(csv.DictReader(open(hp),delimiter='\t'))
        if len(hrows)!=10: errors.append(f'supplemental heading rows {len(hrows)} != 10')
        if sh.get('rows')!=len(hrows): errors.append('supplemental heading manifest row count mismatch')
        hc=Counter(r['class'] for r in hrows)
        if hc!=Counter({'R':4,'M':2,'J':4}) or sh.get('classes')!=dict(hc): errors.append('supplemental heading class counts mismatch')
        if sh.get('body_statement_total')!=sum(tot.values()) or sh.get('counted_separately') is not True or sh.get('overlaps_body_keys') is not False or sh.get('one_heading_one_row') is not True or sh.get('may_restate_body_guidance') is not True:
            errors.append('supplemental heading manifest scope flags mismatch')
        if len({r['key'] for r in hrows})!=len(hrows): errors.append('duplicate supplemental heading key')
        if len({(r['path'],r['line']) for r in hrows})!=len(hrows): errors.append('duplicate supplemental heading path/line')
        for r in hrows:
            key=r['key']; pth=r['path']; ln=int(r['line']); cls=r['class']
            if (pth,ln) in map_line: errors.append(f'supplemental heading overlaps body map {key}')
            if r.get('may_restate_body_guidance')!='yes': errors.append(f'supplemental heading disclosure missing {key}')
            if r.get('status') not in ('partial','enforced','external','retired','reference'): errors.append(f'bad supplemental status {key}')
            if cls=='M' and (r.get('status') not in ('partial','enforced','external','retired') or not r.get('guard_scope','').strip()): errors.append(f'M heading lacks status/guard scope {key}')
            if r.get('disposition') not in ('retained','moved','removed_or_rephrased'): errors.append(f'bad supplemental disposition {key}')
            for part in [x.strip() for x in r.get('references','').split(';') if x.strip()]:
                m=re.match(r'^([A-Za-z0-9_./-]+):(\d+)(?:-(\d+))?$',part)
                if not m: errors.append(f'bad supplemental ref {key}: {part}'); continue
                rp=m.group(1); a=int(m.group(2)); b=int(m.group(3) or m.group(2))
                if not rp.startswith(('.agents/skills/','kernel/','tests/')) or '..' in rp.split('/'):
                    errors.append(f'supplemental ref not implementation/test path {key}: {part}'); continue
                if repo.exists():
                    fp=repo/rp
                    if not fp.is_file(): errors.append(f'supplemental ref missing file {key}: {part}'); continue
                    n=len(fp.read_text(errors='replace').splitlines())
                    if a<1 or b<a or b>n: errors.append(f'supplemental ref out of range {key}: {part}')
            if repo.exists():
                try:
                    blines=subprocess.check_output(['git','show',f'{BASELINE}:{pth}'],cwd=repo,text=True).splitlines()
                    if ln<1 or ln>len(blines) or blines[ln-1]!=r.get('heading',''):
                        errors.append(f'supplemental heading baseline mismatch {key}')
                    sr=load_split()
                    if ln in sr.eligible_lines(blines): errors.append(f'supplemental heading not excluded by splitter {key}')
                    curp=repo/pth
                    if curp.is_file():
                        cur=curp.read_text(errors='replace').splitlines()
                        cl=int(r.get('current_line') or 0)
                        if r.get('disposition')=='retained':
                            if cl<1 or cl>len(cur) or cur[cl-1]!=r.get('heading',''): warnings.append(f'supplemental heading current drift {key}')
                        elif r.get('disposition')=='moved' and (cl<1 or cl>len(cur) or cur[cl-1]!=r.get('heading','')):
                            warnings.append(f'supplemental heading moved-line drift {key}')
                except Exception:
                    errors.append(f'supplemental heading baseline path missing {key}')
        if any(r['path']=='excluded-headings.tsv' for r in inv) or any(r['path']=='excluded-headings.tsv' for r in added_rows):
            errors.append('supplemental headings ledger self-counted in inventory/added paths')
    # removed mechanical
    _,rm=read_gz('removed-mechanical.tsv.gz')
    if len(rm)!=man['sources']['removed_mechanical_rows']: errors.append('removed-mechanical row count mismatch')
    # M ledger
    _,ml=read_gz('m-ledger.tsv.gz'); mkeys={}
    for r in ml:
        key=(r['path'],int(r['line']),int(r['ordinal']))
        if key in mkeys: errors.append(f'duplicate M ledger key {key}')
        mkeys[key]=r
        if r['status'] not in FINAL_STATUSES: errors.append(f'invalid M status {r["status"]}')
        if r['status']=='gap': errors.append(f'gap M status refused by public strict verifier at {r["path"]}:{r["line"]}.{r["ordinal"]}')
        if r['text_disposition'] not in TEXT_DISPOSITIONS: errors.append(f'invalid text disposition {r["text_disposition"]}')
    exp_m={(p,ln,i) for (p,ln),cls in map_line.items() for i,c in enumerate(cls,1) if c=='M'}
    if set(mkeys)!=exp_m: errors.append(f'M ledger coverage mismatch missing={len(exp_m-set(mkeys))} extra={len(set(mkeys)-exp_m)}')
    if len(ml)!=4776: errors.append(f'M ledger rows {len(ml)} != 4776')
    op_rows=[r for r in ml if r['status_source']=='operative']
    if len(op_rows)!=340: errors.append(f'operative disposition keys {len(op_rows)} != 340')
    unresolved=[r for r in ml if r['text_source']=='unresolved' or r['text_disposition']=='unresolved']
    if unresolved: errors.append(f'{len(unresolved)} unresolved changed baseline M keys in public strict build')
    tj=man.get('text_join',{}); vc=Counter()
    for r in ml:
        tr=r.get('text_relation',''); lr=r.get('line_ordinal_relation','')
        if tr=='different': vc['multiset_different_M']+=1
        if tr=='unchanged_normalized': vc['multiset_normalized_only_M']+=1
        if lr!='unchanged': vc['line_ordinal_changed_M']+=1
        if tr=='different' and lr!='unchanged': vc['overlap_multiset_different_and_line_changed']+=1
        if tr=='different' and lr=='unchanged': vc['different_but_line_unchanged']+=1
        if tr!='different' and lr!='unchanged': vc['line_changed_but_multiset_retained']+=1
        if tr=='unchanged_verbatim' and lr=='unchanged': vc['unchanged_verbatim_and_line']+=1
    if dict(vc)!=tj.get('variance',{}): errors.append(f'text-join variance mismatch {dict(vc)} != {tj.get("variance")}')
    if len(unresolved)!=tj.get('missing_changed_without_disposition'): errors.append('text-join missing disposition count mismatch')
    if repo.exists():
        for r in ml:
            if r['ref']:
                for e in resolve_ref(r['ref'],repo): errors.append(f'{r["path"]}:{r["line"]}.{r["ordinal"]}: {e}')
            if r['status'] in ('enforced','partial') and not r['ref']: errors.append(f'{r["path"]}:{r["line"]}.{r["ordinal"]}: {r["status"]} requires ref')
            if r['status'] in ('partial','external','retired','gap') and not r['note']: errors.append(f'{r["path"]}:{r["line"]}.{r["ordinal"]}: {r["status"]} requires note')
    # inventory
    if len(inv)!=252: errors.append(f'inventory rows {len(inv)} != 252')
    for r in inv:
        p=r['path']
        if r['status'] in ('removed_or_replaced','unverified_gap'): errors.append(f'file-level retired/gap label {p}')
        if p in ('GOAL.md','.blob'):
            if r['baseline_bytes']!='-': errors.append(f'private row baseline bytes not - {p}')
            continue
        if repo.exists():
            try:
                hb=int(subprocess.check_output(['git','cat-file','-s',f'{BASELINE}:{p}'],cwd=repo,text=True).strip())
                if int(r['baseline_bytes'])!=hb: errors.append(f'{p}: baseline bytes mismatch')
                if (repo/p).exists() and int(r['current_bytes'])!=(repo/p).stat().st_size: warnings.append(f'{p}: current bytes drift since publication snapshot')
            except Exception as e: errors.append(f'{p}: baseline file missing')
        if r['unit']=='markdown_statement':
            c=map_counts.get(p,Counter())
            if (int(r['R']),int(r['M']),int(r['J']))!=(c['R'],c['M'],c['J']): errors.append(f'{p}: inventory MD counts mismatch')
        elif p in {x['path'] for x in nbase}:
            c=Counter(x['class'] for x in nbase if x['path']==p)
            if (int(r['R']),int(r['M']),int(r['J']))!=(c['R'],c['M'],c['J']): errors.append(f'{p}: inventory nonmd counts mismatch')
    # skills and historical/current status checks
    inv_by_path={r['path']:r for r in inv}
    skills_rows=[r for r in inv if r['path'].startswith('.agents/skills/')]
    if len(skills_rows)!=52: errors.append(f'baseline .agents/skills rows {len(skills_rows)} != 52')
    if any(r['scope'] not in ('code','config') for r in skills_rows): errors.append('.agents/skills contains non-code/config scope')
    if any(r['unit']=='skill_prompt' or 'prompt' in r['unit'] for r in skills_rows): errors.append('.agents/skills contains prompt units')
    if any(r['path'].endswith('.md') or r['path'].endswith('SKILL.md') for r in skills_rows): errors.append('.agents/skills contains Markdown/SKILL.md')
    si=man.get('skills_inventory',{})
    if (si.get('baseline_paths')!=52 or si.get('executable_blood_scripts')!=51 or si.get('config_or_lock')!=1 or si.get('markdown_paths')!=0 or si.get('skill_md_files')!=0 or si.get('prompt_files')!=0): errors.append('skills inventory mismatch')
    if 'review-architecture/actions.blood' not in str(si.get('embedded_prompt_strings','')): errors.append('embedded prompt strings disclosure missing')
    for r in inv:
        p=r['path']
        if p.startswith('docs/verification/') and p.endswith('.md'):
            expected='historical' if p=='docs/verification/decision-run.md' else 'active'
            if r['status']!=expected: errors.append(f'verification status mismatch {p}: {r["status"]} != {expected}')
        if p in ('docs/acceptance.md','docs/regressions.md','CHANGELOG.md') and r['status']!='historical': errors.append(f'historical status mismatch {p}: {r["status"]}')
    # comparison
    _,comp=read_gz('change-comparison.tsv.gz')
    if len(comp)!=177: errors.append('change comparison rows !=177')
    for r in comp:
        for c in 'RMJ':
            if int(r[f'baseline_{c}'])!=int(r[f'retained_verbatim_{c}'])+int(r[f'retained_normalized_{c}'])+int(r[f'different_{c}']): errors.append(f'comparison mismatch {r["path"]} {c}')
    # audience/role accounting consistency
    def new_account():
        return {'files':0,'baseline_bytes':0,'current_bytes':0,
                'R':{'baseline':0,'verbatim':0,'normalized':0,'different':0},
                'M':{'baseline':0,'verbatim':0,'normalized':0,'different':0},
                'J':{'baseline':0,'verbatim':0,'normalized':0,'different':0}}
    comp_by_path={r['path']:r for r in comp}
    def build_accounts(keyfield):
        acc=defaultdict(new_account)
        for r in inv:
            if r['path'] in ('GOAL.md','.blob') or r['status'] in ('private_local','private_empty'):
                continue
            a=acc[r[keyfield]]; a['files']+=1
            if r['baseline_bytes']!='-': a['baseline_bytes']+=int(r['baseline_bytes'])
            a['current_bytes']+=int(r['current_bytes'])
        for p,r in comp_by_path.items():
            i=inv_by_path[p]; a=acc[i[keyfield]]
            for c in 'RMJ':
                a[c]['baseline']+=int(r[f'baseline_{c}'])
                a[c]['verbatim']+=int(r[f'retained_verbatim_{c}'])
                a[c]['normalized']+=int(r[f'retained_normalized_{c}'])
                a[c]['different']+=int(r[f'different_{c}'])
        return {k:acc[k] for k in sorted(acc)}
    if man.get('audience_accounting')!=build_accounts('audience'): errors.append('audience accounting mismatch')
    if man.get('role_accounting')!=build_accounts('role'): errors.append('role accounting mismatch')
    return errors,warnings
def query(path,line,repo):
    if not safe_path(path): return ['unsafe path']
    inv={r['path']:r for r in csv.DictReader(open(HERE/'inventory.tsv'),delimiter='\t')}
    if path not in inv: return [f'path not permitted in baseline inventory: {path}']
    if path in ('GOAL.md','.blob'): return ['private row not readable']
    if not repo.exists(): return ['repo required for git show']
    try: text=subprocess.check_output(['git','show',f'{BASELINE}:{path}'],cwd=repo,text=True,stderr=subprocess.DEVNULL)
    except Exception: return [f'path not tracked at baseline: {path}']
    lines=text.splitlines()
    if line and (line<1 or line>len(lines)): return [f'line out of range for {path}']
    _,map_rows=read_gz('statement-map.tsv.gz'); map_line={(r['path'],int(r['line'])):r['classes'] for r in map_rows}
    _,ml=read_gz('m-ledger.tsv.gz'); mlookup={(r['path'],int(r['line']),int(r['ordinal'])):r for r in ml}
    _,nbase=read_gz('nonmd-baseline.tsv.gz'); _,nadd=read_gz('nonmd-added.tsv.gz')
    sr=load_split(); out=[]
    # headings
    hmap={}; cur='(no preceding heading)'; inf=False
    for i,l in enumerate(lines,1):
        s=l.strip()
        if s.startswith('```') or s.startswith('~~~'): inf=not inf; continue
        if not inf and re.match(r'^#{1,6}\s+',s): cur=re.sub(r'^#{1,6}\s+','',s).strip()
        hmap[i]=cur
    if path in set(p for p,l in map_line):
        elig=sr.eligible_lines(lines)
        cls_by_line={ln:cls for (pp,ln),cls in map_line.items() if pp==path}
        cur_text=(repo/path).read_text(errors='replace') if (repo/path).exists() else ''
        text_rel,line_rel=same_file_relations(lines,cls_by_line,cur_text,sr)
        for ln,parts in sorted(elig.items()):
            if line and ln!=line: continue
            cls=map_line.get((path,ln),'')
            for i,stmt in enumerate(parts,1):
                ch=cls[i-1] if i<=len(cls) else ''
                mr=mlookup.get((path,ln,i),{})
                out.append({'path':path,'line':ln,'ordinal':i,'class':ch,'heading':hmap.get(ln,''),'statement':stmt,'status':mr.get('status',''),'ref':mr.get('ref',''),'note':mr.get('note',''),'text_relation':text_rel.get((ln,i),''),'line_ordinal_relation':line_rel.get((ln,i),''),'text_disposition':mr.get('text_disposition',''),'text_note':mr.get('text_note','')})
    else:
        for r in nbase:
            if r['path']!=path: continue
            if line and not (int(r['line_start'])<=line<=int(r['line_end'])): continue
            a=int(r['line_start']); b=int(r['line_end']); stmt='\n'.join(lines[a-1:b])
            out.append({'path':path,'line':a,'ordinal':r['stmt_start'],'class':r['class'],'heading':hmap.get(a,''),'statement':stmt,'status':r['disposition'],'ref':r['enforcement_path'],'note':r['evidence'],'text_relation':'','line_ordinal_relation':'','text_disposition':'','text_note':''})
        for r in nadd:
            if r['path']!=path: continue
            if line and not (int(r['line_start'])<=line<=int(r['line_end'])): continue
            out.append({'path':path,'line':r['line_start'],'ordinal':r['stmt_start'],'class':r['class'],'heading':'','statement':'(added current unit; not baseline text)','status':r['disposition'],'ref':r['enforcement_path'],'note':r['evidence'],'text_relation':'','line_ordinal_relation':'','text_disposition':'','text_note':''})
    return out
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--verify', action='store_true')
    ap.add_argument('--path', default='')
    ap.add_argument('--line', type=int, default=0)
    ap.add_argument('--repo', default='.')
    ap.add_argument('--headings', action='store_true')
    a=ap.parse_args()
    if a.verify:
        e,w=verify(Path(a.repo)); print(json.dumps({'errors':e,'warnings':w},indent=2)); sys.exit(1 if e else 0)
    if a.headings:
        hp=HERE/'excluded-headings.tsv'
        rows=list(csv.DictReader(open(hp),delimiter='\t'))
        if a.path: rows=[r for r in rows if r['path']==a.path]
        if a.line: rows=[r for r in rows if int(r['line'])==a.line or int(r.get('current_line') or 0)==a.line]
        w=csv.DictWriter(sys.stdout,fieldnames=list(rows[0].keys()) if rows else ['key','path','line','ordinal','class','heading'],delimiter='\t',lineterminator='\n')
        w.writeheader(); w.writerows(rows); return
    if not a.path: ap.error('choose --verify, --path or --headings')
    res=query(a.path,a.line,Path(a.repo))
    if res and isinstance(res[0],str): print(json.dumps({'errors':res},indent=2)); sys.exit(1)
    fields=['path','line','ordinal','class','heading','statement','status','ref','note','text_relation','line_ordinal_relation','text_disposition','text_note']
    w=csv.DictWriter(sys.stdout,fieldnames=fields,delimiter='\t',lineterminator='\n'); w.writeheader(); w.writerows(res)
if __name__=='__main__': main()
