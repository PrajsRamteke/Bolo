"""Fetch the two immutable speech checkpoints. Only needed during installation."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import hashlib
import shutil
import subprocess
import time

ROOT = Path(__file__).resolve().parent / 'models'
VOICE = ROOT / 'voice'
# MLX Audio locates the tokenizer by repository name. Keep our FP16 snapshot
# in a dedicated, offline namespace separate from global Hugging Face caches.
S3_REPO = 'bolo-local/S3Tokenizer-fp16'
S3 = ROOT / 'hub' / ('models--' + S3_REPO.replace('/', '--'))
TOKEN = S3 / 'snapshots/ca158297a6f1d3df7bfa9f83e3fbd33069b99287'
BASE = 'https://huggingface.co/roman220220/chatterbox-multilingual-v3-mlx-8bit/resolve/d5e96cf40319e234b36cbee13a49f22947eba05b/'
TOKEN_URL = 'https://huggingface.co/aufklarer/Chatterbox-Multilingual-hi-MLX-fp16/resolve/ca158297a6f1d3df7bfa9f83e3fbd33069b99287/s3_tokenizer.safetensors'
MB = 1024 * 1024
BLOCK = 10 * MB

def fetch(url, dest, begin, end):
    for trial in range(9):
        offset = dest.stat().st_size if dest.exists() else 0
        if offset == end - begin:
            return
        if offset > end - begin:
            raise ValueError(f'Unexpected partial download at {dest}')
        with dest.open('ab') as out:
            subprocess.run(['curl','-fsSL','--connect-timeout','20','--speed-limit','1500','--speed-time','50','--max-time','360','--range',f'{begin+offset}-{end-1}', url], stdout=out)
        if dest.stat().st_size == end - begin:
            return
        time.sleep(min(trial * 3, 20))
    raise OSError(f'Could not download {dest}. Run this script again to resume.')

def download(url, target, size, sha):
    target.parent.mkdir(exist_ok=True, parents=True)
    if target.exists():
        with target.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest() == sha:
                return
    temp = target.parent / 'pieces'
    temp.mkdir(exist_ok=True)
    parts = [temp / str(i) for i in range(0, size, BLOCK)]
    with ThreadPoolExecutor(8) as pool:
        pending = [pool.submit(fetch, url, p, int(p.name), min(int(p.name)+BLOCK, size)) for p in parts]
        for i, future in enumerate(as_completed(pending), 1):
            future.result()
            print(f'{target.parent.name} {i}/{len(parts)}',flush=True)
    new = target.with_suffix('.partial')
    with new.open('wb') as out:
        for p in parts:
            with p.open('rb') as f:
                shutil.copyfileobj(f, out)
    with new.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest() != sha:
            raise ValueError(f'Failed checksum for {target}')
    new.replace(target)
    for p in parts:
        p.unlink()
    temp.rmdir()

def main():
    download(BASE+'model.safetensors', VOICE/'model.safetensors', 1314474471, 'ef776a1fd7514b16408e36aad28a89a33b3f4fd51cee38c38f2c75f9adfb22a8')
    download(TOKEN_URL, TOKEN/'model.safetensors', 247439800, 'fd544d8de31ecfe5cd247b236528186535a5e29a628ae9f19970daf7fdc3295b')
    (S3/'refs').mkdir(exist_ok=True)
    (S3/'refs/main').write_text(TOKEN.name)
    for file in ('config.json','tokenizer.json','Cangjie5_TC.json','LICENSE'):
        if not (VOICE/file).exists():
            subprocess.run(['curl','-fsSL','--retry','4',BASE+file,'-o',str(VOICE/file)], check=True)
    print('Verified local speech checkpoints.')

if __name__ == '__main__':
    main()
