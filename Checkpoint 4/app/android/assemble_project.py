"""Assemble a standalone Android project from tracked build files + CP4 sources.

Model weights are supplied explicitly because the historical binary lacks a
verified model card/license. No credentials or private enrollment data are copied.
"""
import argparse,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
CP4=ROOT/'Checkpoint 4/app'
BASE=ROOT/'checkpoint3/app/CameraAccess'

def assemble(destination,model=None):
    out=Path(destination).resolve()
    if out.exists():raise SystemExit('Choose a new empty output path; existing paths are never overwritten.')
    out.mkdir(parents=True)
    for name in ['gradlew','gradlew.bat','build.gradle.kts','settings.gradle.kts','gradle.properties','gradle']:
        src=BASE/name;dst=out/name
        shutil.copytree(src,dst) if src.is_dir() else shutil.copy2(src,dst)
    for name in ['build.gradle.kts','proguard-rules.pro','src/main/AndroidManifest.xml','src/main/res']:
        src=BASE/'app'/name;dst=out/'app'/name;dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copytree(src,dst) if src.is_dir() else shutil.copy2(src,dst)
    for name in ['LICENSE', 'NOTICE']:
        shutil.copy2(ROOT/'Checkpoint 2/prototype/meta-wearables-dat-android-main'/name,out/name)
    package=out/'app/src/main/java/com/meta/wearable/dat/externalsampleapps/cameraaccess'
    package.mkdir(parents=True)
    shutil.copy2(CP4/'MainActivity.kt',package/'MainActivity.kt')
    for name in ['camera','mockdevicekit','stream','ui','wearables']:
        shutil.copytree(CP4/name,package/name)
    settings=(out/'settings.gradle.kts').read_text()
    repo='''    maven {
      url = uri("https://maven.pkg.github.com/facebook/meta-wearables-dat-android")
      credentials {
        username = providers.environmentVariable("GITHUB_ACTOR").orNull ?: ""
        password = providers.environmentVariable("GITHUB_TOKEN").orNull ?: ""
      }
    }
'''
    settings=settings.replace('    mavenCentral()\n  }\n}\n\nrootProject', '    mavenCentral()\n'+repo+'  }\n}\n\nrootProject')
    (out/'settings.gradle.kts').write_text(settings)
    (out/'local.properties.example').write_text('# Configure Android SDK locally; do not commit local.properties.\n# sdk.dir=/absolute/path/to/Android/sdk\nmwdat_application_id=\nmwdat_client_token=\n')
    (out/'.gitignore').write_text('local.properties\n.gradle/\n**/build/\n')
    if model:
        src=Path(model).resolve()
        if not src.is_file():raise SystemExit('Model file does not exist.')
        dst=out/'app/src/main/assets';dst.mkdir(parents=True,exist_ok=True)
        shutil.copy2(src,dst/'face_model.tflite')
    print(f'Assembled source project: {out}')
    print('Source assembly is not a successful Android build or a device verification.')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--model');a=p.parse_args();assemble(a.out,a.model)
