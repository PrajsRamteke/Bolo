"""Bolo's loopback-only API. One inference process runs at a time."""
import asyncio
from contextlib import asynccontextmanager
import json
from pathlib import Path
import re
import shutil
import sys
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from download_models import VOICE, TOKEN, S3
from studio import ROOT, TAKES, EXAMPLE, DEMO, VOICES, STYLES, Script, Take, reference, phrases

runs = {}
active = None
worker = None
task = None


@asynccontextmanager
async def lifespan(app):
    TAKES.mkdir(exist_ok=True)
    yield
    if worker and worker.returncode is None:
        worker.terminate()
    if task:
        await task


app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=['127.0.0.1', 'localhost'])


@app.middleware('http')
async def local_only(request: Request, call_next):
    origin = request.headers.get('origin')
    home_link = request.method == 'GET' and request.url.path == '/'
    other_origin = origin and origin != 'http://' + request.headers.get('host', '')
    if not home_link and (other_origin or request.headers.get('sec-fetch-site') == 'cross-site'):
        return JSONResponse({'detail': 'Open Bolo on this Mac.'}, 403)
    if request.method == 'POST' and request.headers.get('content-type', '').split(';')[0] != 'application/json':
        return JSONResponse({'detail': 'Expected JSON.'}, 415)
    response = await call_next(request)
    response.headers['Content-Security-Policy'] = ("default-src 'self'; style-src 'self' 'unsafe-inline'; "
        "object-src 'none'; frame-ancestors 'none'; base-uri 'none'")
    response.headers['X-Content-Type-Options'] = 'nosniff'
    if not request.url.path.startswith('/static/'):
        response.headers['Cache-Control'] = 'no-store'
    return response


@app.exception_handler(RequestValidationError)
async def friendly_error(request, exc):
    error = exc.errors()[0]
    return JSONResponse({'detail': error['msg'].removeprefix('Value error, ')}, 422)


def ready():
    return all(p.is_file() for p in (
        VOICE/'model.safetensors', TOKEN/'model.safetensors', S3/'refs/main',
        VOICE/'config.json', VOICE/'tokenizer.json',
    ))


def metadata(path: Path):
    return json.loads((path / 'take.json').read_text(encoding='utf-8'))


def directory(take_id):
    if take_id == 'sample' and (DEMO/'take.json').is_file():
        return DEMO
    if re.fullmatch(r'[0-9a-f]{32}', take_id) and (TAKES/take_id/'take.json').is_file():
        return TAKES / take_id
    raise HTTPException(404, 'Recording not found.')


@app.get('/')
async def home():
    return FileResponse(ROOT/'static/index.html')


@app.get('/api/studio')
async def studio():
    return dict(ready=ready(), example=EXAMPLE, voices=VOICES, styles=STYLES,
                sample=metadata(DEMO) if (DEMO/'take.json').is_file() else None, active=active)


@app.get('/api/reference/{voice}/{style}')
async def preview(voice: str, style: str):
    if voice not in VOICES or style not in STYLES:
        raise HTTPException(404, 'Voice not found.')
    return FileResponse(reference(voice, style))


@app.post('/api/pronunciation')
async def pronunciation(script: Script):
    return {'spoken': script.spoken()}


@app.get('/api/takes')
async def history():
    return sorted((metadata(f.parent) for f in TAKES.glob('*/take.json')),
                  key=lambda item: item['created'], reverse=True)


@app.get('/api/takes/{take_id}/{extension}')
async def audio(take_id: str, extension: Literal['mp3', 'wav'], save: bool = False):
    path = directory(take_id)
    voice = metadata(path)['voice'].title()
    name = f'Bolo-{voice}-{take_id[:7]}.{extension}'
    return FileResponse(path / f'audio.{extension}', filename=name if save else None,
                        media_type='audio/mpeg' if extension == 'mp3' else 'audio/wav')


@app.delete('/api/takes/{take_id}')
async def delete(take_id: str):
    path = directory(take_id)
    if path == DEMO:
        raise HTTPException(403, 'The built-in sample stays in the studio.')
    shutil.rmtree(path)
    runs.pop(take_id, None)
    return {'deleted': take_id}


async def render(take_id: str, take: Take):
    global active, worker
    status = runs[take_id]
    path = TAKES / take_id
    try:
        worker = await asyncio.create_subprocess_exec(
            sys.executable, '-u', str(ROOT / 'speech.py'), str(path),
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
            cwd=ROOT)
        if status['state'] == 'cancelling':
            worker.terminate()
        else:
            worker.stdin.write(take.model_dump_json().encode())
            worker.stdin.close()
        async for raw in worker.stdout:
            line = raw.decode(errors='replace').strip()
            if line.startswith('BOLO '):
                status.update(json.loads(line[5:]))
            elif line:
                print(line, flush=True)
        code = await worker.wait()
        if status['state'] == 'cancelling':
            status.update(state='cancelled', detail='Generation cancelled.')
        elif code == 0:
            status.update(state='done', percent=100, detail='Ready', take=metadata(path))
        else:
            status.update(state='failed', detail='Speech generation stopped. Try a shorter passage or restart Bolo.')
    except Exception:
        import traceback
        traceback.print_exc()
        status.update(state='failed', detail='The local engine could not complete this take.')
    finally:
        if worker and worker.returncode is None:
            worker.terminate()
            await worker.wait()
        if status['state'] != 'done':
            shutil.rmtree(path, ignore_errors=True)
        worker = None
        active = None


@app.post('/api/jobs', status_code=202)
async def generate(take: Take):
    global active, task
    if active:
        raise HTTPException(409, 'Another take is rendering. Please wait for it to finish.')
    if not ready():
        raise HTTPException(503, 'The voice model is not ready. Finish the local installation first.')
    try:
        chunks = phrases(take)
    except ValueError as error:
        raise HTTPException(422, str(error))
    if len(chunks) > 150 or len(take.spoken()) > 10000:
        raise HTTPException(422, 'Split this script into smaller sections before generating.')
    if not reference(take.voice, take.style).is_file():
        raise HTTPException(503, 'Missing voice reference. Check the references folder.')
    if len(runs) >= 40:
        runs.pop(next(iter(runs)))
    active = uuid4().hex
    runs[active] = dict(id=active, state='running', percent=0, detail='Starting…', voice=take.voice)
    task = asyncio.create_task(render(active, take))
    return runs[active]


@app.get('/api/jobs/{take_id}')
async def job(take_id: str):
    if take_id in runs:
        return runs[take_id]
    return dict(id=take_id, state='done', percent=100, take=metadata(directory(take_id)))


@app.delete('/api/jobs/{take_id}')
async def cancel(take_id: str):
    if take_id != active:
        raise HTTPException(409, 'This take is no longer rendering.')
    runs[active].update(state='cancelling')
    if worker and worker.returncode is None:
        worker.terminate()
    return {'state': 'cancelling'}


app.mount('/static', StaticFiles(directory=ROOT/'static'), name='assets')

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='127.0.0.1', port=7864, access_log=False, log_level='info')
