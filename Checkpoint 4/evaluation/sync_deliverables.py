"""Mirror authored CP4 artifacts into the assignment's root /docs and /app layout."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[2]
CP4=ROOT/'Checkpoint 4'

def main():
    target=ROOT/'docs';target.mkdir(exist_ok=True)
    shutil.copytree(CP4/'docs',target,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    report=(CP4/'docs/FINAL_REPORT.md').read_text()
    report=report.replace('../evaluation/README.md','../Checkpoint%204/evaluation/README.md')
    report=report.replace('../../checkpoint3/','../checkpoint3/')
    (target/'FINAL_REPORT.md').write_text(report)
    (ROOT/'app').mkdir(exist_ok=True)
    shutil.copytree(CP4/'app/web',ROOT/'app/web',dirs_exist_ok=True)
    print('Mirrored CP4 docs and browser app into root docs/ and app/web/.')
if __name__=='__main__':main()
