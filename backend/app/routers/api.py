"""
Rutas API REST para Libro Matriz FP.
Reemplaza todas las llamadas de google.script.run.
"""

import html
import json
import base64
from typing import Dict, Any, Optional
from starlette.requests import Request
from starlette.responses import JSONResponse, HTMLResponse
import datetime
from backend.app.core.auth import (
    sesion, alcanza_cue, AuthException, PermissionDeniedException,
    obtener_usuarios_panel, guardar_usuario_panel, eliminar_usuario_panel,
    _guardar_usuarios_locales
)
from backend.app.services.datos_service import (
    cursos_del_panel, buscar_curso, leer_curso, guardar_notas,
    guardar_estudiante, leer_acta, guardar_acta, obtener_analitico,
    obtener_resumen, obtener_estadisticas, importar_excel_en_sistema, crear_curso_manual,
    sincronizar_cursos_locales, obtener_institucion_usuario,
    obtener_nomina_egresados, actualizar_encabezado_curso,
    obtener_legajo_estudiante, guardar_documento_legajo_estudiante,
    _CURSOS_IMPORTADOS, _guardar_cursos_disco,
    _LEGAJOS_ESTUDIANTES, _guardar_legajos_disco,
    _ENCABEZADO_DEMO, _ESTUDIANTES_DEMO, _ACTA_DEMO_MESA, _ACTA_DEMO_ESTUDIANTES
)
from backend.app.services.instalador_service import instalar_panel, importar_cursos_de_carpeta
from backend.app.core.config import PANEL_ID

from backend.app.services.titulos_service import (
    listar_solicitudes, crear_o_reingresar_solicitud, aprobar_solicitud,
    observar_solicitud, aprobar_en_lote, aprobar_estudiantes_curso,
    validar_certificado_por_numero, registrar_impresion_certificado,
    _SOLICITUDES_CACHE, _CORRELATIVO_POR_ANIO, _guardar_solicitudes_disco,
    _reconstruir_correlativos
)

def get_current_user_email(request: Request, allow_default: bool = False) -> str:
    """
    Obtiene el email del usuario desde:
    1. Header 'X-User-Email'
    2. Header 'Authorization: Bearer <email_o_token>'
    3. Query parameter '?email=...'
    4. Por defecto (solo si allow_default=True): primer usuario activo del Panel
    """
    email = request.headers.get("x-user-email")
    if not email:
        email = request.query_params.get("email")
    if not email:
        auth_header = request.headers.get("authorization", "")
        if auth_header.startswith("Bearer "):
            email = auth_header.split(" ", 1)[1]
    
    if not email and allow_default:
        usuarios = obtener_usuarios_panel()
        if usuarios:
            email = usuarios[0].get("Email", "")
    
    return str(email or "").strip().lower()

async def api_inicio(request: Request) -> JSONResponse:
    try:
        email = get_current_user_email(request)
        s = sesion(email)
        todos_cursos = cursos_del_panel()
        cursos_visibles = [
            c for c in todos_cursos
            if alcanza_cue(s, c.get("cue"))
        ]
        
        return JSONResponse({
            "ok": True,
            "sesion": {
                "nombre": s["nombre"],
                "email": s["email"],
                "rol": s["rol"],
                "cues": s.get("cues", []),
                "puedeCargar": s["puedeCargar"],
                "verTodo": s["verTodo"],
                "esTitulos": bool(s.get("esTitulos")),
                "esDirectoraTitulos": bool(s.get("esDirectoraTitulos")),
                "puedeAprobarTitulos": bool(s.get("puedeAprobarTitulos", s.get("esTitulos"))),
                "puedeVerRac": bool(s.get("puedeVerRac", True)),
                "puedeAdministrarUsuarios": bool(s.get("puedeAdministrarUsuarios"))
            },
            "institucionUsuario": obtener_institucion_usuario(s),
            "cursos": cursos_visibles
        })
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=500)

async def api_sincronizar_cursos(request: Request) -> JSONResponse:
    """Sincroniza en el servidor los cursos importados o creados almacenados en el navegador."""
    try:
        email = get_current_user_email(request, allow_default=False)
        s = sesion(email)
        if not (s.get("puedeCargar") or s.get("verTodo") or s.get("esTitulos")):
            raise PermissionDeniedException(
                f"Tu rol ({s.get('rol')}) es de consulta: no puedes sincronizar cursos."
            )
        body = await request.json()
        paquetes = body.get("paquetes", {})
        restaurados = sincronizar_cursos_locales(paquetes, sesion_usr=s)
        return JSONResponse({"ok": True, "restaurados": restaurados})
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=400)

async def api_curso(request: Request) -> JSONResponse:
    try:
        id_curso = request.path_params.get("id_curso", "")
        email = get_current_user_email(request)
        s = sesion(email)
        curso = buscar_curso(id_curso)
        if not curso:
            return JSONResponse({"ok": False, "error": "Curso no encontrado."}, status_code=404)
        
        if not alcanza_cue(s, curso.get("cue")):
            return JSONResponse({"ok": False, "error": "Acceso denegado a esta institución."}, status_code=403)
        
        datos = leer_curso(curso["id"])
        datos["curso"] = curso
        datos["puedeCargar"] = bool(s["puedeCargar"] and str(curso.get("estado")).lower() != "cerrado")
        
        return JSONResponse({"ok": True, "datos": datos, "paquete": _CURSOS_IMPORTADOS.get(id_curso)})
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=500)

async def api_guardar_notas(request: Request) -> JSONResponse:
    try:
        id_curso = request.path_params.get("id_curso", "")
        email = get_current_user_email(request)
        s = sesion(email)
        body = await request.json()
        cambios = body.get("cambios", [])
        
        res = guardar_notas(id_curso, cambios, s)
        return JSONResponse({"ok": True, "guardados": res["guardados"], "paquete": res.get("paquete")})
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=400)

async def api_guardar_estudiante(request: Request) -> JSONResponse:
    try:
        id_curso = request.path_params.get("id_curso", "")
        email = get_current_user_email(request)
        s = sesion(email)
        body = await request.json()
        
        res = guardar_estudiante(id_curso, body, s)
        return JSONResponse({"ok": True, "fila": res["fila"], "estudiante": res.get("estudiante"), "paquete": res.get("paquete")})
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=400)

async def api_crear_curso(request: Request) -> JSONResponse:
    try:
        email = get_current_user_email(request, allow_default=False)
        s = sesion(email)
        if not s.get("puedeCargar"):
            raise PermissionDeniedException(
                f"Tu rol ({s.get('rol')}) es de consulta: no puedes crear cursos."
            )
        body = await request.json()
        curso = crear_curso_manual(body, s)
        return JSONResponse({"ok": True, "curso": curso, "paquete": _CURSOS_IMPORTADOS.get(curso["id"])})
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=400)

async def api_acta(request: Request) -> JSONResponse:
    try:
        id_curso = request.path_params.get("id_curso", "")
        email = get_current_user_email(request)
        s = sesion(email)
        
        datos_acta = leer_acta(id_curso, s)
        return JSONResponse({"ok": True, "acta": datos_acta})
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=500)

async def api_guardar_acta(request: Request) -> JSONResponse:
    try:
        id_curso = request.path_params.get("id_curso", "")
        email = get_current_user_email(request)
        s = sesion(email)
        body = await request.json()
        
        mesa = body.get("mesa")
        cambios = body.get("cambios", [])
        res = guardar_acta(id_curso, mesa, cambios, s)
        return JSONResponse({"ok": True, "guardados": res["guardados"], "paquete": res.get("paquete")})
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=400)

async def api_analitico(request: Request) -> JSONResponse:
    try:
        id_curso = request.path_params.get("id_curso", "")
        email = get_current_user_email(request)
        s = sesion(email)
        
        documento = request.query_params.get("documento", "")
        fecha = request.query_params.get("fecha")
        certificado = request.query_params.get("certificado")
        
        res = obtener_analitico(id_curso, documento, fecha, certificado, s)
        return JSONResponse({"ok": True, "analitico": res})
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=500)

async def api_resumen(request: Request) -> JSONResponse:
    try:
        email = get_current_user_email(request)
        s = sesion(email)
        filtros = {
            "escuela": request.query_params.get("escuela", ""),
            "cue": request.query_params.get("cue", ""),
            "desde": request.query_params.get("desde", ""),
            "hasta": request.query_params.get("hasta", ""),
            "estado": request.query_params.get("estado", "todos")
        }
        est = obtener_estadisticas(s, filtros=filtros)
        return JSONResponse({"ok": True, "resumen": est["porEscuela"], "estadisticas": est})
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=500)

async def api_usuarios(request: Request) -> JSONResponse:
    try:
        if request.method == "GET":
            usuarios = obtener_usuarios_panel()
            return JSONResponse({"ok": True, "usuarios": usuarios})
        
        email = get_current_user_email(request)
        s = sesion(email)
        body = await request.json()

        if request.method == "POST":
            usr = guardar_usuario_panel(body, s)
            return JSONResponse({"ok": True, "usuario": usr})
        elif request.method == "DELETE":
            email_obj = body.get("Email") or request.query_params.get("email", "")
            eliminar_usuario_panel(email_obj, s)
            return JSONResponse({"ok": True, "eliminado": email_obj})

        return JSONResponse({"ok": False, "error": "Método no soportado"}, status_code=405)
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=400)

async def api_instalar_panel(request: Request) -> JSONResponse:
    try:
        email = get_current_user_email(request, allow_default=False)
        s = sesion(email)
        if not (s.get("puedeAdministrarUsuarios") or s.get("verTodo")):
            raise PermissionDeniedException("Solo Dirección DETP / Coordinación puede instalar el panel.")
        try:
            body = await request.json() if request.method == "POST" else {}
        except Exception:
            body = {}
        if not isinstance(body, dict):
            body = {}
        admin = body.get("adminEmail", email)
        res = instalar_panel(admin)
        return JSONResponse({"ok": True, "panel": res})
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=500)

async def api_importar_cursos(request: Request) -> JSONResponse:
    try:
        email = get_current_user_email(request, allow_default=False)
        s = sesion(email)
        if not (s.get("puedeAdministrarUsuarios") or s.get("verTodo")):
            raise PermissionDeniedException("Solo Dirección DETP / Coordinación puede importar cursos desde Drive.")
        body = await request.json()
        folder_id = body.get("folderId")
        panel_id = body.get("panelId", PANEL_ID)
        cantidad = importar_cursos_de_carpeta(folder_id, panel_id)
        return JSONResponse({"ok": True, "importados": cantidad})
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=500)

async def api_importar_excel(request: Request) -> JSONResponse:
    """Recibe un Viejo Excel (.xlsm o .xlsx) en base64 y crea el curso con su nómina y notas."""
    try:
        email = get_current_user_email(request, allow_default=False)
        s = sesion(email)
        if not (s.get("puedeCargar") or s.get("verTodo") or s.get("esTitulos")):
            raise PermissionDeniedException(
                f"Tu rol ({s.get('rol')}) es de consulta: no puedes importar cursos."
            )
        body = await request.json()
        nombre_archivo = str(body.get("nombreArchivo", "")).strip()
        b64_str = str(body.get("contenidoBase64", "")).strip()
        if not b64_str or not nombre_archivo:
            return JSONResponse({"ok": False, "error": "No subió ningún archivo."}, status_code=400)
        if "," in b64_str:
            b64_str = b64_str.split(",", 1)[1]
        contenido = base64.b64decode(b64_str)
        if not contenido:
            return JSONResponse({"ok": False, "error": "No subió ningún archivo."}, status_code=400)
        res = importar_excel_en_sistema(contenido, nombre_archivo, s)
        return JSONResponse({"ok": True, **res})
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=400)

# ==================== MÓDULO CIRCUITO DE CERTIFICADOS (TÍTULOS) ====================

async def api_listar_solicitudes(request: Request) -> JSONResponse:
    """Lista pedidos de certificados según permisos de rol."""
    try:
        email = get_current_user_email(request)
        s = sesion(email)
        estado_filtro = request.query_params.get("estado")
        id_curso = request.query_params.get("id_curso")
        
        solicitudes = listar_solicitudes(s, estado_filtro=estado_filtro, id_curso=id_curso)
        return JSONResponse({"ok": True, "solicitudes": solicitudes})
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=500)

async def api_crear_solicitud(request: Request) -> JSONResponse:
    """La escuela solicita la emisión de certificado para un estudiante aprobado."""
    try:
        email = get_current_user_email(request)
        s = sesion(email)
        if not (s.get("puedeCargar") or s.get("puedeAprobarTitulos")):
            raise PermissionDeniedException("Tu rol es de consulta: no puedes solicitar certificados.")
        body = await request.json()
        id_curso = body.get("idCurso", "")
        documento = body.get("documento", "")

        curso = buscar_curso(id_curso)
        if not curso:
            return JSONResponse({"ok": False, "error": "Curso no encontrado."}, status_code=404)

        if not s.get("verTodo") and not alcanza_cue(s, curso.get("cue")):
            return JSONResponse({"ok": False, "error": "No tienes permiso para solicitar certificados en esta institución."}, status_code=403)

        datos = leer_curso(curso["id"])
        estudiante_encontrado = None
        for est in datos.get("estudiantes", []):
            if str(est.get("documento")).strip() == str(documento).strip():
                estudiante_encontrado = est
                break

        if not estudiante_encontrado:
            return JSONResponse({"ok": False, "error": f"No se encontró al estudiante con DNI {documento} en este curso."}, status_code=404)

        # Crear, reingresar o solicitar duplicado
        es_duplicado = bool(body.get("esDuplicado", False))
        motivo_duplicado = str(body.get("motivoDuplicado", "")).strip()
        auto_aprobar = bool(body.get("autoAprobar", False) and s.get("puedeAprobarTitulos"))
        sol = crear_o_reingresar_solicitud(
            id_curso=id_curso,
            documento=documento,
            sesion_usr=s,
            datos_estudiante=estudiante_encontrado,
            datos_curso=curso,
            es_duplicado=es_duplicado,
            motivo_duplicado=motivo_duplicado
        )
        if auto_aprobar:
            sol = aprobar_solicitud(sol["id"], s)
        return JSONResponse({"ok": True, "solicitud": sol})
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=400)

async def api_aprobar_solicitud(request: Request) -> JSONResponse:
    """El rol 'titulos' aprueba la solicitud y asigna el número oficial."""
    try:
        id_solicitud = request.path_params.get("id_solicitud", "")
        email = get_current_user_email(request)
        s = sesion(email)
        body = await request.json() if request.method == "POST" else {}
        num_cert = body.get("numeroCertificado")

        sol = aprobar_solicitud(id_solicitud, s, numero_certificado=num_cert)
        return JSONResponse({"ok": True, "solicitud": sol})
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=400)

async def api_observar_solicitud(request: Request) -> JSONResponse:
    """El rol 'titulos' observa la solicitud indicando motivo obligatorio."""
    try:
        id_solicitud = request.path_params.get("id_solicitud", "")
        email = get_current_user_email(request)
        s = sesion(email)
        body = await request.json()
        motivo = body.get("motivo", "")

        sol = observar_solicitud(id_solicitud, motivo, s)
        return JSONResponse({"ok": True, "solicitud": sol})
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=400)

async def api_aprobar_lote_solicitudes(request: Request) -> JSONResponse:
    """El rol 'titulos' aprueba múltiples solicitudes en bloque."""
    try:
        email = get_current_user_email(request)
        s = sesion(email)
        body = await request.json()
        ids = body.get("ids", [])

        aprobados = aprobar_en_lote(ids, s)
        return JSONResponse({"ok": True, "aprobados": aprobados, "cantidad": len(aprobados)})
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=400)


async def api_aprobar_titulos_curso(request: Request) -> JSONResponse:
    """El rol 'titulos' aprueba individualmente o en un clic todos los egresados de un curso."""
    try:
        id_curso = request.path_params.get("id_curso", "")
        email = get_current_user_email(request)
        s = sesion(email)
        try:
            body = await request.json()
        except Exception:
            body = {}
        if not isinstance(body, dict):
            body = {}

        documentos = body.get("documentos")
        if documentos is None and body.get("documento"):
            documentos = [str(body.get("documento")).strip()]
        elif isinstance(documentos, str):
            documentos = [documentos.strip()] if documentos.strip() else None
        elif isinstance(documentos, list) and len(documentos) == 0:
            documentos = None

        res = aprobar_estudiantes_curso(id_curso, documentos, s)
        return JSONResponse({"ok": True, **res})
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except ValueError as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=400)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=500)


async def api_nomina_egresados(request: Request) -> JSONResponse:
    """Devuelve la planilla institucional 'NÓMINA DE EGRESADOS' filtrada por curso/CUE/ciclo."""
    try:
        email = get_current_user_email(request)
        s = sesion(email)
        cue = request.query_params.get("cue")
        id_curso = request.query_params.get("id_curso")
        ciclo = request.query_params.get("ciclo")
        filtro = request.query_params.get("filtro") or "todos"
        res = obtener_nomina_egresados(
            cue=cue,
            id_curso=id_curso,
            ciclo=ciclo,
            filtro=filtro,
            sesion_usr=s
        )
        return JSONResponse({"ok": True, "nomina": res})
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except ValueError as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=400)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=500)


async def api_actualizar_encabezado(request: Request) -> JSONResponse:
    """Actualiza metadatos del encabezado del curso (fechas 1C/2C, domicilio, duración, docente, etc.)."""
    try:
        id_curso = request.path_params.get("id_curso", "")
        email = get_current_user_email(request)
        s = sesion(email)
        body = await request.json()
        res = actualizar_encabezado_curso(id_curso, body if isinstance(body, dict) else {}, s)
        return JSONResponse({"ok": True, **res})
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=400)


async def api_legajo_estudiante(request: Request) -> JSONResponse:
    """Obtiene (GET) o sube/elimina (POST) documentos del legajo digital del alumno (DNI, Partida de Nacimiento, Título Primario/Secundario/Superior)."""
    try:
        id_curso = request.path_params.get("id_curso", "")
        email = get_current_user_email(request)
        s = sesion(email)
        if request.method == "GET":
            documento = request.query_params.get("documento", "")
            res = obtener_legajo_estudiante(id_curso, documento, s)
            return JSONResponse({"ok": True, "legajo": res})

        body = await request.json()
        documento = str(body.get("documento", "")).strip()
        tipo_doc = str(body.get("tipo", "")).strip()
        data_url = str(body.get("dataUrl", "")).strip()
        nombre_archivo = str(body.get("nombreArchivo", "")).strip()
        mime_type = str(body.get("mimeType", "")).strip()
        nivel_titulo = str(body.get("nivelTitulo", "")).strip()
        res = guardar_documento_legajo_estudiante(
            id_curso=id_curso,
            documento=documento,
            tipo_doc=tipo_doc,
            data_url=data_url,
            nombre_archivo=nombre_archivo,
            mime_type=mime_type,
            nivel_titulo=nivel_titulo,
            sesion_usr=s
        )
        return JSONResponse({"ok": True, "legajo": res})
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=400)


async def api_imprimir_analitico(request: Request) -> JSONResponse:
    """Registra la impresión única del certificado y lo bloquea para futuras impresiones."""
    try:
        id_curso = request.path_params.get("id_curso", "")
        email = get_current_user_email(request)
        s = sesion(email)
        body = await request.json()
        documento = body.get("documento", "")

        sol = registrar_impresion_certificado(id_curso, documento, s)
        return JSONResponse({"ok": True, "solicitud": sol})
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=400)

async def api_validar_certificado(request: Request) -> JSONResponse:
    """Endpoint JSON público para validar un certificado vía QR."""
    nro = request.query_params.get("nro", "")
    dni = request.query_params.get("dni", "")
    res = validar_certificado_por_numero(nro, dni)
    return JSONResponse({"ok": True, "validacion": res})

async def pagina_validar_certificado(request: Request) -> HTMLResponse:
    """Página web pública devuelta al escanear el código QR del certificado (solo ficha de datos del alumno y registro de diploma, nunca genera el certificado)."""
    nro = request.query_params.get("nro", "").strip()
    dni = request.query_params.get("dni", "").strip().replace(".", "")
    id_curso = request.query_params.get("curso", "").strip()
    res = validar_certificado_por_numero(nro, dni)

    # Enriquecer con los datos del alumno del curso (buscando primero en id_curso y luego en todos los cursos del panel)
    est_extra = {}
    enc_extra = {}
    candidatos_curso = []
    if id_curso:
        candidatos_curso.append(id_curso)
    if res.get("idCurso") and res.get("idCurso") not in candidatos_curso:
        candidatos_curso.append(res.get("idCurso"))
    try:
        for c_item in cursos_del_panel():
            cid_item = c_item.get("id", "")
            if cid_item and cid_item not in candidatos_curso:
                candidatos_curso.append(cid_item)
    except Exception:
        if "curso-peluquero-ep6-demo" not in candidatos_curso:
            candidatos_curso.append("curso-peluquero-ep6-demo")

    for cid in candidatos_curso:
        try:
            datos_c = leer_curso(cid)
            enc_c = datos_c.get("encabezado", {})
            if not enc_extra:
                enc_extra = enc_c
            for e in datos_c.get("estudiantes", []):
                doc_e = str(e.get("documento", "")).strip().replace(".", "")
                if dni and doc_e == dni:
                    est_extra = e
                    enc_extra = enc_c
                    break
            if est_extra:
                break
        except Exception:
            pass

    nombre_est = res.get("estudiante") or (f"{est_extra.get('apellido', '')}, {est_extra.get('nombres', '')}".strip(", ") if est_extra else "—")
    doc_raw = str(res.get("documento") or est_extra.get("documento") or dni or "—").replace(".", "")
    if len(doc_raw) == 8 and doc_raw.isdigit():
        doc_est = f"{doc_raw[:2]}.{doc_raw[2:5]}.{doc_raw[5:]}"
    elif len(doc_raw) == 7 and doc_raw.isdigit():
        doc_est = f"{doc_raw[:1]}.{doc_raw[1:4]}.{doc_raw[4:]}"
    else:
        doc_est = doc_raw

    fecha_nac = est_extra.get("fechaNac") or "—"
    prov_nac = est_extra.get("provincia") or "Jujuy"
    pais_nac = est_extra.get("pais") or "Argentina"
    lugar_nac = f"{prov_nac} ({pais_nac})"
    oferta_est = res.get("oferta") or enc_extra.get("oferta") or "—"
    inst_est = res.get("institucion") or enc_extra.get("establecimiento") or "—"
    cue_est = res.get("cue") or enc_extra.get("cue") or "3800612-00"
    ciclo_est = str(res.get("ciclo") or enc_extra.get("ciclo") or "2026")
    libro_est = enc_extra.get("libro") or "1"
    folio_est = str(est_extra.get("folio") or "1")

    cue_limpio = "".join(ch for ch in str(cue_est) if ch.isdigit()) or "380061200"
    corr_5 = "".join(ch for ch in folio_est if ch.isdigit()).zfill(5) if any(ch.isdigit() for ch in folio_est) else "00001"
    nro_mostrar = res.get("numeroCertificado") or nro or f"{ciclo_est}-{cue_limpio}-{corr_5}"
    fecha_aprob = res.get("fechaAprobacion") or ""

    def _esc(val: Any) -> str:
        return html.escape(str(val if val is not None else ""), quote=True)

    nombre_est_esc = _esc(nombre_est)
    doc_est_esc = _esc(doc_est)
    fecha_nac_esc = _esc(fecha_nac)
    lugar_nac_esc = _esc(lugar_nac)
    oferta_est_esc = _esc(oferta_est)
    nro_mostrar_esc = _esc(nro_mostrar)
    inst_est_esc = _esc(inst_est)
    cue_est_esc = _esc(cue_est)
    libro_est_esc = _esc(libro_est)
    folio_est_esc = _esc(folio_est)
    ciclo_est_esc = _esc(ciclo_est)
    fecha_aprob_esc = _esc(fecha_aprob)

    es_dup_qr = bool(res.get("esDuplicado", False))
    etiqueta_dup_esc = _esc(res.get("etiquetaEjemplar") or ("DUPLICADO" if es_dup_qr else "ORIGINAL"))
    nro_ant_esc = _esc(res.get("numeroCertificadoAnterior") or "")

    badge = '<div style="background:#e6f4ea;border:2px solid #34a853;color:#137333;padding:14px;border-radius:8px;font-size:16px;font-weight:bold;text-align:center;margin:16px 0">✅ VERIFICACIÓN OFICIAL · DATOS DEL EGRESADO Y REGISTRO DE DIPLOMA</div>'
    if es_dup_qr:
        reemplazo_txt = f" (emitido en reemplazo del Certificado original N° {nro_ant_esc})" if nro_ant_esc else ""
        badge += (
            f'<div style="background:#fff4e5;border:2px solid #e37400;color:#b06000;padding:12px 14px;border-radius:8px;font-size:14.5px;font-weight:bold;text-align:center;margin:12px 0">'
            f'📄 AVISO OFICIAL: ESTE CERTIFICADO ES UN EJEMPLAR {etiqueta_dup_esc}<br>'
            f'<span style="font-size:12.5px;font-weight:600">Emitido por la Dirección de Títulos con Nuevo N° de Registro {nro_mostrar_esc}{reemplazo_txt}.</span>'
            f'</div>'
        )
    fila_ejemplar = (
        f'<tr style="border-bottom:1px solid #e3e8ee;background:#fff8eb"><td style="padding:9px 6px;color:#b06000"><b>Carácter del Certificado:</b></td><td style="padding:9px 6px;color:#b06000"><b>{etiqueta_dup_esc} (Nuevo N° {nro_mostrar_esc})</b></td></tr>'
        if es_dup_qr else
        f'<tr style="border-bottom:1px solid #e3e8ee"><td style="padding:9px 6px;color:#555"><b>Carácter del Certificado:</b></td><td style="padding:9px 6px"><b>ORIGINAL</b></td></tr>'
    )
    fila_fecha_aprob = (
        f'<tr style="border-bottom:1px solid #e3e8ee"><td style="padding:9px 6px;color:#555"><b>Fecha de Aprobación:</b></td><td style="padding:9px 6px">{fecha_aprob_esc}</td></tr>'
        if fecha_aprob_esc else ""
    )
    detalle = f"""
    <table style="width:100%;border-collapse:collapse;margin-top:14px;font-size:14px">
      <tr style="border-bottom:1px solid #e3e8ee"><td style="padding:9px 6px;color:#555;width:46%"><b>Apellido y Nombres:</b></td><td style="padding:9px 6px"><b>{nombre_est_esc}</b></td></tr>
      <tr style="border-bottom:1px solid #e3e8ee"><td style="padding:9px 6px;color:#555"><b>Documento (DNI):</b></td><td style="padding:9px 6px"><b>{doc_est_esc}</b></td></tr>
      <tr style="border-bottom:1px solid #e3e8ee"><td style="padding:9px 6px;color:#555"><b>Fecha de Nacimiento:</b></td><td style="padding:9px 6px">{fecha_nac_esc}</td></tr>
      <tr style="border-bottom:1px solid #e3e8ee"><td style="padding:9px 6px;color:#555"><b>Lugar de Nacimiento:</b></td><td style="padding:9px 6px">{lugar_nac_esc}</td></tr>
      <tr style="border-bottom:1px solid #e3e8ee;background:#f8fbff"><td style="padding:9px 6px;color:#1F4E78"><b>Se recibió de (Certificación):</b></td><td style="padding:9px 6px;color:#1F4E78"><b>{oferta_est_esc}</b></td></tr>
      <tr style="border-bottom:1px solid #e3e8ee;background:#f8fbff"><td style="padding:9px 6px;color:#1F4E78"><b>N° de Registro de Diploma:</b></td><td style="padding:9px 6px;color:#1F4E78"><b>{nro_mostrar_esc}</b></td></tr>
      {fila_ejemplar}
      {fila_fecha_aprob}
      <tr style="border-bottom:1px solid #e3e8ee"><td style="padding:9px 6px;color:#555"><b>Institución de la que egresó:</b></td><td style="padding:9px 6px"><b>{inst_est_esc}</b> (CUE {cue_est_esc})</td></tr>
      <tr style="border-bottom:1px solid #e3e8ee"><td style="padding:9px 6px;color:#555"><b>Libro Actas / Folio:</b></td><td style="padding:9px 6px">Libro Actas N° {libro_est_esc} · Folio N° {folio_est_esc}</td></tr>
      <tr><td style="padding:9px 6px;color:#555"><b>Cohorte / Ciclo Lectivo:</b></td><td style="padding:9px 6px">{ciclo_est_esc}</td></tr>
    </table>
    """

    html_doc = f"""<!DOCTYPE html>
    <html lang="es-AR">
    <head>
      <meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <title>Verificación de Egresado · Dirección de Títulos Jujuy</title>
    </head>
    <body style="font-family:Segoe UI,Arial,sans-serif;background:#f6f8fa;margin:0;padding:20px">
      <div style="max-width:560px;margin:16px auto;background:#fff;border:1px solid #c9d3dd;border-radius:10px;padding:24px;box-shadow:0 4px 14px rgba(0,0,0,0.08)">
        <div style="text-align:center;border-bottom:1px solid #eee;padding-bottom:14px">
          <img src="/img/escudo_nacional.png" alt="Escudo" style="height:56px">
          <h2 style="margin:8px 0 2px;color:#1F4E78;font-size:17px">Ministerio de Educación de Jujuy · Secretaría de Gestión Educativa</h2>
          <div style="font-size:13px;font-weight:600;color:#1F4E78">Dirección de Educación Técnico Profesional - Dirección de Títulos</div>
        </div>
        {badge}
        {detalle}
        <div style="margin-top:20px;padding-top:12px;border-top:1px solid #eee;text-align:center;font-size:11px;color:#777">
          Constancia oficial de verificación de datos del egresado y registro de diploma.<br>
          Esta consulta pública no emite ni reproduce el certificado analítico.
        </div>
      </div>
    </body>
    </html>"""
    return HTMLResponse(html_doc)


async def api_backup_sistema(request: Request) -> JSONResponse:
    """
    Exporta (GET) o restaura (POST) una Copia de Seguridad Completa del sistema:
    cursos importados/creados, notas RAC, actas, solicitudes y certificados de Títulos,
    contadores correlativos de certificados y usuarios registrados.
    """
    try:
        email = get_current_user_email(request)
        s = sesion(email)
        if not (s.get("puedeAdministrarUsuarios") or s.get("verTodo") or s.get("esTitulos")):
            raise PermissionDeniedException("Solo Coordinación DETP o Dirección de Títulos puede gestionar Copias de Seguridad.")

        if request.method == "GET":
            ahora = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            usuarios_actuales = obtener_usuarios_panel()
            backup_data = {
                "sistema": "Libro Matriz / RAC y Títulos · DETP Jujuy",
                "version": "2026.11",
                "fechaExportacion": ahora,
                "exportadoPor": s.get("email", ""),
                "cursosImportados": _CURSOS_IMPORTADOS,
                "legajosEstudiantes": _LEGAJOS_ESTUDIANTES,
                "solicitudesTitulos": _SOLICITUDES_CACHE,
                "correlativosTitulos": {str(k): int(v) for k, v in _CORRELATIVO_POR_ANIO.items()},
                "usuarios": usuarios_actuales,
                "demoCurso": {
                    "encabezado": _ENCABEZADO_DEMO,
                    "estudiantes": _ESTUDIANTES_DEMO,
                    "actaMesa": _ACTA_DEMO_MESA,
                    "actaEstudiantes": _ACTA_DEMO_ESTUDIANTES
                }
            }
            return JSONResponse({
                "ok": True,
                "backup": backup_data,
                "resumen": {
                    "totalCursos": len(_CURSOS_IMPORTADOS) + 1,
                    "totalSolicitudes": len(_SOLICITUDES_CACHE),
                    "totalUsuarios": len(usuarios_actuales),
                    "fecha": ahora
                }
            })

        # POST: Restaurar copia de seguridad
        if not (s.get("puedeAdministrarUsuarios") or s.get("verTodo")):
            raise PermissionDeniedException("Tu rol es de supervisión: no puedes sobrescribir ni restaurar Copias de Seguridad.")

        body = await request.json()
        bkp = body.get("backup") if isinstance(body, dict) and "backup" in body else body
        if not isinstance(bkp, dict):
            return JSONResponse({"ok": False, "error": "El archivo de respaldo no tiene un formato JSON válido."}, status_code=400)

        modo = str(body.get("modo", "combinar")).strip().lower() if isinstance(body, dict) else "combinar"

        cursos_bkp = bkp.get("cursosImportados")
        if isinstance(cursos_bkp, dict):
            if modo == "reemplazar":
                _CURSOS_IMPORTADOS.clear()
            for cid, cpaq in cursos_bkp.items():
                if isinstance(cpaq, dict) and "resumenCurso" in cpaq and "datosCurso" in cpaq:
                    _CURSOS_IMPORTADOS[cid] = cpaq
            _guardar_cursos_disco()

        sols_bkp = bkp.get("solicitudesTitulos")
        if isinstance(sols_bkp, dict):
            if modo == "reemplazar":
                _SOLICITUDES_CACHE.clear()
            for sid, sobj in sols_bkp.items():
                if isinstance(sobj, dict) and sobj.get("id"):
                    _SOLICITUDES_CACHE[sid] = sobj

        legs_bkp = bkp.get("legajosEstudiantes")
        if isinstance(legs_bkp, dict):
            if modo == "reemplazar":
                _LEGAJOS_ESTUDIANTES.clear()
            for kl, vl in legs_bkp.items():
                if isinstance(vl, dict):
                    _LEGAJOS_ESTUDIANTES[kl] = vl
            _guardar_legajos_disco()

        corr_bkp = bkp.get("correlativosTitulos")
        if isinstance(corr_bkp, dict):
            for k, v in corr_bkp.items():
                try:
                    anio_k = int(k)
                    val_v = int(v)
                    if val_v > _CORRELATIVO_POR_ANIO.get(anio_k, 0):
                        _CORRELATIVO_POR_ANIO[anio_k] = val_v
                except Exception:
                    pass
        _reconstruir_correlativos()
        _guardar_solicitudes_disco()

        usrs_bkp = bkp.get("usuarios")
        if isinstance(usrs_bkp, list) and len(usrs_bkp) > 0:
            actuales = obtener_usuarios_panel() if modo != "reemplazar" else []
            mapa_u = {str(u.get("Email", "")).strip().lower(): u for u in actuales if u.get("Email")}
            for u_new in usrs_bkp:
                if isinstance(u_new, dict) and u_new.get("Email"):
                    mapa_u[str(u_new["Email"]).strip().lower()] = u_new
            _guardar_usuarios_locales(list(mapa_u.values()))

        demo_bkp = bkp.get("demoCurso")
        if isinstance(demo_bkp, dict):
            if isinstance(demo_bkp.get("encabezado"), dict):
                _ENCABEZADO_DEMO.update(demo_bkp["encabezado"])
            if isinstance(demo_bkp.get("estudiantes"), list) and demo_bkp["estudiantes"]:
                _ESTUDIANTES_DEMO.clear()
                _ESTUDIANTES_DEMO.extend(demo_bkp["estudiantes"])
            if isinstance(demo_bkp.get("actaMesa"), dict):
                _ACTA_DEMO_MESA.update(demo_bkp["actaMesa"])
            if isinstance(demo_bkp.get("actaEstudiantes"), list) and demo_bkp["actaEstudiantes"]:
                _ACTA_DEMO_ESTUDIANTES.clear()
                _ACTA_DEMO_ESTUDIANTES.extend(demo_bkp["actaEstudiantes"])

        return JSONResponse({
            "ok": True,
            "cursosRestaurados": len(_CURSOS_IMPORTADOS) + 1,
            "solicitudesRestauradas": len(_SOLICITUDES_CACHE),
            "usuariosRestaurados": len(obtener_usuarios_panel())
        })
    except (AuthException, PermissionDeniedException) as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=403)
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=400)
