"""Bounded builds for reviewed local samples; no job dispatch or authorization."""
import argparse
import json
import tempfile
from pathlib import Path
from hashlib import sha256
from factory.runtime.source_snapshot import inspect_with_contents
from factory.runtime.web_package import inventory
from tools.web_production import package

ROOT = Path(__file__).resolve().parents[1] / 'products/standard'
PRODUCTS = {'focus': 'MAX Focus Studio', 'pattern': 'MAX Pattern Lab Standard'}


def build(name, profile, output):
    if name not in PRODUCTS or profile not in ('review', 'candidate'):
        raise ValueError('unrecognized local build')
    # Exact file names and reviewed in-repository sources; no imported scripts or network.
    files = {'index.html': (ROOT / name / 'index.html').read_bytes(),
             'app.js': (ROOT / name / 'app.js').read_bytes(),
             'store.js': (ROOT / 'shared/store.js').read_bytes(),
             'style.css': (ROOT / 'shared/style.css').read_bytes()}
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        for filename, content in files.items():
            (stage / filename).write_bytes(content)
        snapshot, observed = inspect_with_contents(stage)
    if snapshot['findings'] or any(observed[k] != files[k] for k in ('index.html','app.js')):
        raise ValueError('source inspection failed')
    files['build.json'] = (json.dumps({'product': PRODUCTS[name], 'version': '0.2.0',
                                      'profile': profile, 'factoryTier': 2}, sort_keys=True) + '\n').encode()
    output.mkdir(parents=True, exist_ok=False)
    log=[]
    checked=package(output, files, lambda action, **values: log.append({'action':action,**values}))
    for path, data in checked.items():
        (output/path).write_bytes(data)
    manifest={'product':PRODUCTS[name], 'productVersion':'0.2.0', 'factoryTier':2,
              'gamesTier':None, 'configuration':profile, 'source':inventory(files),
              'artifact':{'name':'site.zip', 'sha256':sha256((output/'site.zip').read_bytes()).hexdigest()},
              'qualification':'NOT_VERIFIED', 'governorDecisionId':None,
              'publication':'NOT_SUBMITTED', 'authorization':'NOT_VERIFIED',
              'buildMethod':'local-source-inspection-and-U03-packer', 'operations':log}
    (output/'release.json').write_text(json.dumps(manifest,indent=2)+'\n')
    return manifest


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--profile', choices=['review','candidate'], default='review')
    args=parser.parse_args()
    for product in PRODUCTS:
        print(json.dumps(build(product,args.profile,args.output/product)['artifact']))
