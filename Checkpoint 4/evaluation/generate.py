"""Release a deterministic synthetic vector benchmark; no people or images."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from policy import normalize

SEEDS = [49201, 49202, 49203, 49204]
CONDITIONS = ['clean_known', 'borderline_known', 'weak_known', 'interrupted_known',
              'identity_switch_known', 'random_unknown', 'transient_impostor', 'persistent_impostor']


def sample_with_cosine(rng, center, rho):
    noise = rng.normal(size=len(center))
    noise -= np.dot(noise, center) * center
    noise /= np.linalg.norm(noise)
    return rho * center + np.sqrt(1-rho*rho) * noise


def generate(out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    records, files = [], []
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        centers = normalize(rng.normal(size=(40,128)))
        templates = normalize(np.repeat(centers,3,axis=0) + rng.normal(0,.015,(120,128)))
        owners = np.repeat(np.arange(40),3)
        queries, validity, episode_meta = [], [], []
        for condition in CONDITIONS:
            for repetition in range(25):
                target = int(rng.integers(40)); wrong = (target+1)%40
                known = condition.endswith('_known')
                frames, valid = [], []
                for frame in range(12):
                    center = centers[target]
                    if condition == 'random_unknown':
                        vector = normalize(rng.normal(size=128))
                    else:
                        mean, sd = {'clean_known':(.84,.025),'borderline_known':(.62,.055),
                                    'weak_known':(.51,.055),'interrupted_known':(.84,.02),
                                    'identity_switch_known':(.82,.025),'transient_impostor':(.25,.035),
                                    'persistent_impostor':(.66,.035)}[condition]
                        if condition == 'identity_switch_known' and frame < 2:
                            center = centers[wrong]
                        if condition == 'transient_impostor' and frame == 0:
                            mean = .82
                        rho = float(np.clip(rng.normal(mean,sd),.01,.98))
                        vector = sample_with_cosine(rng,center,rho)
                    frames.append(vector)
                    valid.append(condition != 'interrupted_known' or frame in [0,2])
                episode = f'{seed}-{condition}-{repetition:02d}'
                episode_meta.append({'episode_id':episode,'seed':seed,'condition':condition,
                                     'truth':target if known else -1,'frames':12,'frame_interval_ms':100})
                queries.append(frames); validity.append(valid)
        filename=f'fixture-{seed}.npz'; path=out/filename
        np.savez_compressed(path,templates=templates,owners=owners,queries=np.array(queries),valid=np.array(validity))
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        # NPZ container timestamps are not part of the logical content hash.
        logical=hashlib.sha256(b''.join(a.tobytes() for a in [templates,owners,np.array(queries),np.array(validity)])).hexdigest()
        files.append({'file':filename,'sha256':digest,'logical_sha256':logical})
        records.extend(episode_meta)
    (out/'episodes.json').write_text(json.dumps(records,indent=2)+'\n')
    manifest={'dataset':'ContextLens policy benchmark v1','created_for':'Checkpoint 4, Track B',
              'data_type':'synthetic normalized vectors; no real people, images, or device frames',
              'seeds':SEEDS,'dimension':128,'roster_identities':40,'templates_per_identity':3,
              'episodes':len(records),'frames_per_episode':12,'frame_interval_ms':100,
              'conditions':CONDITIONS,'files':files,
              'limits':'Cosine distributions are deliberately constructed stress conditions, not estimates of FaceNet performance, face demographics, or physical distance.'}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    return manifest

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',default=str(Path(__file__).resolve().parents[1]/'docs/study_materials/fixtures'));args=p.parse_args();print(json.dumps(generate(args.out),indent=2))
