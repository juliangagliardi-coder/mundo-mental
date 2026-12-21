"""CirujanoAST: Localización, validación, extracción y sustitución quirúrgica atómica en disco."""
from __future__ import annotations

import ast
import hashlib
import os
import textwrap
from pathlib import Path
from typing import Optional, Tuple


class ErrorCirugiaAST(Exception):
    pass


class FuncionNoEncontradaError(ErrorCirugiaAST):
    pass


class IncompatibilidadSintacticaError(ErrorCirugiaAST):
    pass


class CirujanoAST:
    @staticmethod
    def calcular_sha256(ruta_archivo: Path) -> str:
        hasher = hashlib.sha256()
        with open(ruta_archivo, "rb") as f:
            while bloque := f.read(65536):
                hasher.update(bloque)
        return hasher.hexdigest()

    @staticmethod
    def validar_sintaxis(codigo_fuente: str) -> ast.AST:
        try:
            return ast.parse(codigo_fuente)
        except SyntaxError as err:
            raise IncompatibilidadSintacticaError(f"Sintaxis inválida: {err}") from err

    @staticmethod
    def _buscar_funcion(arbol: ast.AST, nombre_funcion: str) -> Optional[ast.AST]:
        """Busca `def`/`async def` por nombre simple (a cualquier profundidad) o calificado (`Clase.metodo`)."""
        tipos = (ast.FunctionDef, ast.AsyncFunctionDef)
        *clases, simple = nombre_funcion.split(".")
        if not clases:
            return next((n for n in ast.walk(arbol) if isinstance(n, tipos) and n.name == simple), None)
        cuerpo = arbol.body  # type: ignore[attr-defined]
        for nombre_clase in clases:
            clase = next((n for n in cuerpo if isinstance(n, ast.ClassDef) and n.name == nombre_clase), None)
            if clase is None:
                return None
            cuerpo = clase.body
        return next((n for n in cuerpo if isinstance(n, tipos) and n.name == simple), None)

    @classmethod
    def extraer_coordenadas_funcion(cls, codigo_archivo: str, nombre_funcion: str) -> Tuple[int, int, int]:
        arbol = cls.validar_sintaxis(codigo_archivo)
        nodo = cls._buscar_funcion(arbol, nombre_funcion)
        if nodo is None:
            raise FuncionNoEncontradaError(f"No se encontró la función '{nombre_funcion}' en el archivo.")
        lineno_inicio = nodo.lineno
        lineno_fin = nodo.end_lineno if nodo.end_lineno is not None else lineno_inicio
        linea_def = codigo_archivo.splitlines()[lineno_inicio - 1]
        indentacion = len(linea_def) - len(linea_def.lstrip())
        return lineno_inicio, lineno_fin, indentacion

    @classmethod
    def extraer_codigo_funcion(cls, codigo_archivo: str, nombre_funcion: str) -> str:
        inicio, fin, _ = cls.extraer_coordenadas_funcion(codigo_archivo, nombre_funcion)
        lineas = codigo_archivo.splitlines(keepends=True)
        codigo_bloque = "".join(lineas[inicio - 1 : fin])
        return textwrap.dedent(codigo_bloque)

    @classmethod
    def aislar_y_normalizar_funcion(cls, codigo_candidato: str, nombre_funcion: str) -> str:
        arbol = cls.validar_sintaxis(textwrap.dedent(codigo_candidato))
        simple = nombre_funcion.split(".")[-1]  # un método llega como `Clase.metodo`, pero el candidato es solo `def metodo`
        for nodo in ast.walk(arbol):
            if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)) and nodo.name == simple:
                # Sin decoradores: el reemplazo empieza en la línea `def` y conserva los decoradores del original;
                # si el candidato los repitiera quedarían duplicados (@staticmethod @staticmethod ...).
                nodo.decorator_list = []
                return ast.unparse(nodo)
        raise FuncionNoEncontradaError(f"La respuesta no contiene la función '{nombre_funcion}'.")

    @classmethod
    def reemplazar_funcion_en_fuente(
        cls, codigo_archivo_original: str, nombre_funcion: str, nuevo_codigo_funcion: str
    ) -> str:
        codigo_normalizado = cls.aislar_y_normalizar_funcion(nuevo_codigo_funcion, nombre_funcion)
        inicio, fin, indentacion = cls.extraer_coordenadas_funcion(codigo_archivo_original, nombre_funcion)
        lineas_originales = codigo_archivo_original.splitlines(keepends=True)

        prefijo_indent = " " * indentacion
        lineas_nuevas = []
        for linea in codigo_normalizado.splitlines():
            lineas_nuevas.append(f"{prefijo_indent}{linea}\n" if linea.strip() else "\n")

        parte_previa = lineas_originales[: inicio - 1]
        parte_posterior = lineas_originales[fin:]
        codigo_resultado = "".join(parte_previa) + "".join(lineas_nuevas) + "".join(parte_posterior)
        cls.validar_sintaxis(codigo_resultado)
        return codigo_resultado

    @staticmethod
    def apartar_archivo_corrupto(ruta: Path, sufijo: str = "corrupto") -> Path:
        """Renombra un archivo a `<nombre>.<sufijo>` (sin pisar uno anterior) y devuelve la nueva ruta."""
        ruta = Path(ruta)
        destino = ruta.with_name(f"{ruta.name}.{sufijo}")
        n = 1
        while destino.exists():
            n += 1
            destino = ruta.with_name(f"{ruta.name}.{sufijo}{n}")
        os.replace(ruta, destino)
        return destino

    @staticmethod
    def detectar_fin_de_linea(ruta: Path) -> str:
        """`"\r\n"` si el archivo usa CRLF en la mayoría de sus líneas; en cualquier otro caso `"\n"`."""
        try:
            datos = Path(ruta).read_bytes()
        except OSError:
            return "\n"
        crlf = datos.count(b"\r\n")
        return "\r\n" if crlf and crlf * 2 >= datos.count(b"\n") else "\n"

    @classmethod
    def escribir_archivo_atomico(cls, ruta_destino: Path, contenido_nuevo: str, fin_de_linea: str = "\n") -> None:
        """Escribe `contenido_nuevo` (con `\n` como separador) usando `fin_de_linea` (`\n` o `\r\n`) en el disco."""
        if fin_de_linea not in ("\n", "\r\n"):
            raise ValueError(f"Fin de línea no válido: {fin_de_linea!r}")
        ruta_destino = Path(ruta_destino).resolve()
        directorio = ruta_destino.parent
        directorio.mkdir(parents=True, exist_ok=True)
        ruta_temporal = directorio / f".tmp_{ruta_destino.name}_{os.getpid()}"
        try:
            with open(ruta_temporal, "w", encoding="utf-8", newline=fin_de_linea) as f:
                f.write(contenido_nuevo)
                f.flush()
                os.fsync(f.fileno())
            os.replace(ruta_temporal, ruta_destino)
        except Exception as e:
            if ruta_temporal.exists():
                ruta_temporal.unlink(missing_ok=True)
            raise OSError(f"Fallo durante la escritura atómica: {e}") from e
