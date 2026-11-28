# [REVISION 2026-11-27] HMAC-SHA256 sobre JSON canonico, resumen de tokens y generacion de secretos.
"""Pruebas HMAC sobre JSON canónico. Demuestran pertenencia a una instalación."""
import base64
import hashlib
import hmac
import json
import secrets


def canonico(datos):
    """JSON canonico en bytes."""
    return json.dumps(datos, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()


def firmar(secreto_b64, datos):
    """HMAC-SHA256 hexadecimal con un secreto en base64."""
    clave = base64.b64decode(secreto_b64)
    return hmac.new(clave, canonico(datos), hashlib.sha256).hexdigest()


def verificar(secreto_b64, datos, prueba):
    """Compara la prueba en tiempo constante."""
    return hmac.compare_digest(firmar(secreto_b64, datos), prueba or '')


def resumen_token(token):
    """El servidor guarda solo el SHA-256 del token; el token nunca sale del equipo."""
    return hashlib.sha256(token.encode()).hexdigest()


def nuevo_token():
    """Token aleatorio URL-safe (32 bytes)."""
    return secrets.token_urlsafe(32)


def nuevo_secreto():
    """Secreto aleatorio en base64 (32 bytes)."""
    return base64.b64encode(secrets.token_bytes(32)).decode()
