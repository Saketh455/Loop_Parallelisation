import json, shutil, uuid
from pathlib import Path
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse
from analyzer.parser import parse_loops
from analyzer.dependency_checker import analyze
from analyzer.flang_runner import generate_fir
from analyzer.report_generator import summary, csv_report, pdf_report

ROOT=Path(__file__).parent; UPLOADS=ROOT/'uploads'; RESULTS=ROOT/'results'; UPLOADS.mkdir(exist_ok=True); RESULTS.mkdir(exist_ok=True)
app=FastAPI(title='Fortran Loop Parallelization API')
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_methods=['*'], allow_headers=['*'])
@app.get('/')
def health():
    return {'status':'ok','service':'Fortran Loop Parallelization API','docs':'/docs'}
def meta(fid):
    p=UPLOADS/f'{fid}.json'
    if not p.exists(): raise HTTPException(404,'File not found')
    return json.loads(p.read_text())
@app.post('/api/upload')
async def upload(file: UploadFile=File(...)):
    if Path(file.filename or '').suffix.lower() not in {'.f90','.f95','.for'}: raise HTTPException(400,'Only .f90, .f95 and .for files are allowed')
    fid=uuid.uuid4().hex[:12]; target=UPLOADS/f'{fid}{Path(file.filename).suffix.lower()}'
    with target.open('wb') as out: shutil.copyfileobj(file.file,out)
    (UPLOADS/f'{fid}.json').write_text(json.dumps({'fileName':file.filename,'path':str(target)})); return {'fileId':fid}
@app.post('/api/analyze/{file_id}')
def run_analysis(file_id:str):
    info=meta(file_id); source=Path(info['path']).read_text(errors='replace'); loops=[analyze(x) for x in parse_loops(source)]; fir, error=generate_fir(info['path'])
    report={'fileId':file_id,'fileName':info['fileName'],'source':source,'fir':fir,'mlir':fir,'compilerWarning':error,'loops':loops,'summary':summary(loops)}
    (RESULTS/f'{file_id}.json').write_text(json.dumps(report,indent=2)); return report
@app.get('/api/results/{file_id}')
def results(file_id:str):
    p=RESULTS/f'{file_id}.json'
    if not p.exists(): raise HTTPException(404,'Analysis not run')
    return json.loads(p.read_text())
@app.get('/api/report/{file_id}')
def report(file_id:str, format:str='json'):
    data=results(file_id)
    if format=='json':
        return JSONResponse(content=data, headers={'Content-Disposition':f'attachment; filename={file_id}.json'})
    if format=='csv': return PlainTextResponse(csv_report(data),headers={'Content-Disposition':f'attachment; filename={file_id}.csv'})
    if format=='pdf':
        out=RESULTS/f'{file_id}.pdf'; pdf_report(data,out); return FileResponse(out,filename=f'{file_id}.pdf')
    raise HTTPException(400, 'format must be json, csv, or pdf')
