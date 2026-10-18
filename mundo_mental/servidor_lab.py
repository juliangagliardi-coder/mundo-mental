'''Servidor del laboratorio visual de Tierra. Solo escucha en 127.0.0.1.'''
from __future__ import annotations
import argparse,json,threading
from dataclasses import replace
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs,urlparse
from .aprender_auto import Registro
from .buzon import Buzon
from .entrenamientos import buscar
from .laboratorio_visual import actividad,experimento,funcion_cuadratica
from .razonador import ConfigRazonador,RazonadorHTTP
from .retos_ajedrez import PROBLEMAS,es_solucion,instruccion_ajedrez,turno
from .ruta_estudio import RutaEstudio,enunciado,rutas
MAX=8192;WEB=Path(__file__).with_name('web');PAG={'/':'visor_lab.html','/intentos':'intentos.html'};HOST={'127.0.0.1','localhost'};Q=chr(39);CSP=f'default-src {Q}none{Q}; script-src {Q}unsafe-inline{Q}; style-src {Q}unsafe-inline{Q}; connect-src {Q}self{Q}'
class Lab:
 def __init__(s,r='.mente'):s.b=Buzon(r);s.r=RutaEstudio(r);s.reg=Registro(r);s.raz=None;s.lock=threading.Lock()
 def estado(s):
  ac=s.r._leer()['activas'];return {'secciones':[{**s.r.avance(c),'activa':c in ac,'siguiente':s.r.siguiente(c)} for c in sorted(rutas())]}
 def intentos(s):return {'intentos':s.reg.ultimos(80)}
 def problemas(s):
  h=s.r._leer()['hechos'];return {'problemas':[{'id':i,'nombre':p['nombre'],'fen':p['fen'],'turno':turno(p['fen']),'hecho':h.get(i)} for i,p in PROBLEMAS.items()]}
 def comprobar(s,i,j):
  if i not in PROBLEMAS:raise KeyError('Problema desconocido')
  return {'ok':es_solucion(i,j[:40])}
 def _modelo(s):
  if s.raz is None:
   c=ConfigRazonador.desde_entorno()
   if c is None:raise ValueError('Faltan MUNDO_MENTAL_API_KEY y MUNDO_MENTAL_MODELO.')
   s.raz=RazonadorHTTP(replace(c,tiempo_max=240,max_tokens=80),max_llamadas=10**9)
  return s.raz
 def tierra(s,i):
  if i not in PROBLEMAS:raise KeyError('Problema desconocido')
  with s.lock:x=str(s._modelo().responder(instruccion_ajedrez(i))).strip()
  if not x:raise ValueError('El modelo no respondio.')
  ok=es_solucion(i,x);s.reg.anotar({'id':i,'tema':'mate en 1: '+PROBLEMAS[i]['nombre'],'reto':i,'intento':1,'maximo':1,'ok':ok,'estado':'hecho' if ok else 'fallo','motivo':'ok' if ok else 'jugada_incorrecta','codigo':x[:200]});s.r.marcar(i,ok);return {'respuesta':x[:200],'ok':ok}
 def asignar(s,i):s.b.enviar(('Estudia y muestra un resultado visual: '+enunciado(i))[:2000]);return {'id':i,'enunciado':enunciado(i)}
class H(BaseHTTPRequestHandler):
 def log_message(s,*x):pass
 def out(s,c,b,t):s.send_response(c);s.send_header('Content-Type',t);s.send_header('Content-Length',str(len(b)));s.send_header('Content-Security-Policy',CSP);s.send_header('Cache-Control','no-store');s.end_headers();s.wfile.write(b)
 def js(s,c,d):s.out(c,json.dumps(d,ensure_ascii=False).encode(),'application/json; charset=utf-8')
 def good(s):return (s.headers.get('Host')or'').rsplit(':',1)[0] in HOST
 def body(s):
  n=int(s.headers.get('Content-Length')or 0)
  if n>MAX:raise ValueError('Cuerpo demasiado grande')
  d=json.loads(s.rfile.read(n)or b'{}')
  if not isinstance(d,dict):raise ValueError('Se esperaba JSON')
  return d
 def do_GET(s):
  if not s.good():return s.js(403,{'error':'host no permitido'})
  u=urlparse(s.path);l=s.server.lab
  if u.path in PAG:
   try:return s.out(200,(WEB/PAG[u.path]).read_bytes(),'text/html; charset=utf-8')
   except OSError:return s.js(404,{'error':'pagina ausente'})
  if u.path=='/api/estado':return s.js(200,l.estado())
  if u.path=='/api/intentos':return s.js(200,l.intentos())
  if u.path=='/api/ajedrez':return s.js(200,l.problemas())
  if u.path=='/api/chat':return s.js(200,{'chat':l.b.conversacion(50)})
  if u.path=='/api/actividad':
   try:return s.js(200,actividad((parse_qs(u.query).get('id')or[''])[0]))
   except KeyError as e:return s.js(400,{'error':str(e)})
  if u.path=='/api/experimento':
   q=parse_qs(u.query);g=lambda k,d:float((q.get(k)or[d])[0]);return s.js(200,experimento(g('temperatura',['20']),g('masa',['1']),g('fuerza',['10'])))
  if u.path=='/api/matematicas':
   q=parse_qs(u.query);g=lambda k,d:float((q.get(k)or[d])[0]);return s.js(200,funcion_cuadratica(g('a',['1']),g('b',['0']),g('c',['0'])))
  if u.path=='/api/catalogo':
   q=parse_qs(u.query);z=buscar((q.get('q')or[''])[0],(q.get('cat')or[''])[0])[:250];return s.js(200,{'total':len(z),'items':[{k:e[k] for k in('id','categoria','subcategoria','nombre','verificable')}for e in z]})
  s.js(404,{'error':'no existe'})
 def do_POST(s):
  if not s.good():return s.js(403,{'error':'host no permitido'})
  l=s.server.lab
  try:
   d=s.body()
   if s.path=='/api/chat':return s.js(200,{'id':l.b.enviar(str(d.get('texto','')))})
   if s.path=='/api/activar':return s.js(200,{'activas':l.r.activar(str(d.get('categoria','')),bool(d.get('activa',True)))})
   if s.path=='/api/marcar':l.r.marcar(str(d.get('id','')),bool(d.get('ok')));return s.js(200,{'ok':True})
   if s.path=='/api/asignar':return s.js(200,l.asignar(str(d.get('id',''))))
   if s.path=='/api/ajedrez/comprobar':return s.js(200,l.comprobar(str(d.get('id','')),str(d.get('jugada',''))))
   if s.path=='/api/ajedrez/tierra':return s.js(200,l.tierra(str(d.get('id',''))))
   s.js(404,{'error':'no existe'})
  except (ValueError,KeyError)as e:s.js(400,{'error':str(e).strip(Q)[:220]})
def main():
 p=argparse.ArgumentParser();p.add_argument('--raiz',default='.mente');p.add_argument('--puerto',type=int,default=8765);a=p.parse_args();x=ThreadingHTTPServer(('127.0.0.1',a.puerto),H);x.lab=Lab(a.raiz);print(f'Laboratorio en http://127.0.0.1:{a.puerto}')
 try:x.serve_forever()
 except KeyboardInterrupt:pass
if __name__=='__main__':main()
