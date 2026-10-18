'''Aprendizaje automatico de todas las secciones de Tierra.

Las tareas con verificador objetivo se marcan HECHO/FALLO y se corrigen con reintentos. Las actividades
creativas o conceptuales tambien se trabajan solas, pero son EN_REVISION: nunca se marcan como superadas
sin una evidencia comprobable. Asi Tierra no puede aprobarse a si misma por escribir algo plausible.
'''

from __future__ import annotations

import argparse
import json
import time
from dataclasses import replace
from pathlib import Path
from typing import Any

from .laboratorio_visual import politica
from .razonador import ConfigRazonador, RazonadorHTTP
from .retos_ajedrez import PROBLEMAS, es_solucion, instruccion_ajedrez
from .retos_programacion import RETOS
from .ruta_estudio import RutaEstudio, enunciado, rutas
from .verificador import Verificador

NL = chr(10); FENCE = chr(96) * 3; INTENTOS = 3; LENGUAJES_BLOQUE = ('python', 'py', 'python3')


def tema_de(id_: str) -> str: return id_.rsplit('.', 1)[-1]

def extraer_codigo(texto: str) -> str:
    partes = texto.split(FENCE)
    if len(partes) < 3: return texto.strip()
    bloques = []
    for b in partes[1::2]:
        p = b.split(NL, 1)[0].strip().lower()
        bloques.append((b.split(NL, 1)[1] if p in LENGUAJES_BLOQUE and NL in b else b).strip())
    return max(bloques, key=len) if bloques else ''


class Registro:
    def __init__(self, raiz: str | Path = '.mente'): self.ruta = Path(raiz) / 'control' / 'intentos.jsonl'
    def anotar(self, d: dict[str, Any]) -> None:
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        with self.ruta.open('a', encoding='utf-8') as f: f.write(json.dumps({'t': time.time(), **d}, ensure_ascii=False) + NL)
    def ultimos(self, n: int = 60) -> list[dict[str, Any]]:
        try: lineas = self.ruta.read_text(encoding='utf-8').splitlines()[-max(1,n):]
        except OSError: return []
        salida=[]
        for x in reversed(lineas):
            try: d=json.loads(x)
            except ValueError: continue
            if isinstance(d,dict): salida.append(d)
        return salida


def _instruccion(t: str) -> str:
    return f'Escribe en Python {t}{NL}Responde SOLO con un bloque {FENCE}python con codigo, sin explicaciones, print ni input.'


class Autoaprendiz:
    def __init__(self, razonador: Any, raiz: str | Path = '.mente', verificador: Verificador | None = None, intentos: int = INTENTOS):
        self.razonador=razonador; self.ruta=RutaEstudio(raiz); self.registro=Registro(raiz); self.verificador=verificador or Verificador(tiempo_max=5.0); self.intentos=max(1,int(intentos)); self.vistos=set()
    def categorias(self) -> list[str]:
        activas=[c for c in self.ruta._leer()['activas'] if c in rutas()]
        return activas or ['programacion']
    def ids(self,c: str) -> list[str]:
        if c=='ajedrez': return list(PROBLEMAS)
        return [i for n in sorted(rutas()[c]) for i in rutas()[c][n]]
    def pendientes(self,c: str,h: dict[str,bool]) -> list[str]:
        ids=self.ids(c); return [i for i in ids if i not in h]+[i for i in ids if h.get(i) is False and i not in self.vistos]
    def _sin_modelo(self,b:dict[str,Any],n:int)->None:
        self.registro.anotar({**b,'intento':n,'ok':None,'estado':'esperando_modelo','motivo':'modelo_'+(getattr(self.razonador,'ultimo_error','') or 'sin_respuesta'),'detalle':'El modelo no respondio; no cuenta como fallo.','codigo':''})
    def _revision(self,id_:str)->None:
        texto=enunciado(id_); crudo=str(self.razonador.responder(texto+' Responde con un resultado concreto, breve y comprobable visualmente.')).strip()
        b={'id':id_,'tema':tema_de(id_).replace('_',' '),'reto':id_,'intento':1,'maximo':1,'codigo':crudo[:3000]}
        if not crudo: self._sin_modelo(b,1); return
        self.registro.anotar({**b,'ok':None,'estado':'en_revision','motivo':'requiere_revision','detalle':'Actividad creativa o conceptual: se muestra su resultado pero no se aprueba sola.'})
    def resolver(self,id_:str)->bool|None:
        if politica(id_)=='revision': self._revision(id_); return None
        if id_.startswith('ajedrez.'): return self._ajedrez(id_)
        tema=tema_de(id_)
        if tema not in RETOS:
            self._revision(id_); return None
        nombre,texto,pruebas=RETOS[tema]; b={'id':id_,'tema':tema.replace('_',' '),'reto':nombre,'maximo':self.intentos}; aviso=''
        for n in range(1,self.intentos+1):
            crudo=str(self.razonador.responder(_instruccion(texto)+aviso)).strip()
            if not crudo: self._sin_modelo(b,n); return None
            codigo=extraer_codigo(crudo); r=self.verificador.verificar(codigo,pruebas)
            self.registro.anotar({**b,'intento':n,'ok':r.ok,'estado':'hecho' if r.ok else 'corrigiendo','motivo':r.motivo,'detalle':r.detalle,'codigo':codigo,'duracion':round(r.duracion,3)})
            if r.ok: self.ruta.marcar(id_,True); return True
            aviso=f'{NL}{NL}Fallo ({r.motivo}): {r.detalle}. Corrige y responde solo con codigo.'
        self.ruta.marcar(id_,False); return False
    def _ajedrez(self,id_:str)->bool|None:
        b={'id':id_,'tema':'mate en 1: '+PROBLEMAS[id_]['nombre'],'reto':tema_de(id_),'maximo':self.intentos}; aviso=''
        for n in range(1,self.intentos+1):
            crudo=str(self.razonador.responder(instruccion_ajedrez(id_)+aviso)).strip()
            if not crudo:self._sin_modelo(b,n);return None
            ok=es_solucion(id_,crudo);self.registro.anotar({**b,'intento':n,'ok':ok,'estado':'hecho' if ok else 'corrigiendo','motivo':'ok' if ok else 'jugada_incorrecta','detalle':'' if ok else 'La jugada no da mate en 1.','codigo':crudo[:200]})
            if ok:self.ruta.marcar(id_,True);return True
            aviso=NL+'Tu jugada no da mate. Prueba otra; responde solo con la jugada.'
        self.ruta.marcar(id_,False);return False
    def paso(self)->tuple[str,bool|None]|None:
        h=self.ruta._leer()['hechos']; cand=[]
        for c in self.categorias():
            p=self.pendientes(c,h)
            if p: cand.append((self.ruta.avance(c)['fraccion'],c,p[0]))
        if not cand:return None
        id_=min(cand)[2];self.vistos.add(id_);return id_,self.resolver(id_)


def main()->None:
    p=argparse.ArgumentParser();p.add_argument('--raiz',default='.mente');p.add_argument('--pausa',type=float,default=2);p.add_argument('--intentos',type=int,default=INTENTOS);a=p.parse_args()
    c=ConfigRazonador.desde_entorno()
    if c is None: print('Faltan MUNDO_MENTAL_API_KEY o MUNDO_MENTAL_MODELO.');return
    auto=Autoaprendiz(RazonadorHTTP(replace(c,tiempo_max=240,max_tokens=700),max_llamadas=10**9),a.raiz,intentos=a.intentos);raiz=Path(a.raiz)
    print('Autoaprendiz activo. Elige secciones en el laboratorio.')
    try:
        while not (raiz/'PARAR').exists():
            r=auto.paso()
            if r is None: time.sleep(30)
            elif r[1] is None: time.sleep(10)
            else: print(r[0]+(': HECHO' if r[1] else ': FALLO'));time.sleep(max(0,a.pausa))
    except KeyboardInterrupt: pass
if __name__=='__main__':main()
