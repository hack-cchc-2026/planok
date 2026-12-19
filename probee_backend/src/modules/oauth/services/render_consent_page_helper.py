from html import escape

from src.shared.constants.oauth_constants import SCOPE_LABELS, SUPPORTED_SCOPES
from src.shared.helpers.oauth.oauth_helpers import is_loopback_redirect, redirect_host

STYLE = """
*{box-sizing:border-box}body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;
background:#f6f4ef;font-family:Inter,system-ui,-apple-system,sans-serif;color:#33415b;padding:24px}
main{width:100%;max-width:420px;background:#fff;border:1px solid rgba(15,23,42,.08);border-radius:16px;
box-shadow:0 16px 40px -16px rgba(15,23,42,.18);padding:28px}
h1{font-size:20px;color:#0f172a;margin:0 0 4px}p{font-size:14px;line-height:1.5;margin:0 0 12px}
.brand{display:flex;align-items:center;gap:10px;font-weight:600;color:#0f172a;margin-bottom:20px}
.logo{width:32px;height:32px;border-radius:9px;background:#F26B1D url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 36 36'%3E%3Cpath d='m9.5 18.8 5.6 5.6L26.8 11.6' fill='none' stroke='%23fff' stroke-width='4.6' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E") center/100% no-repeat}
.box{background:#f6f4ef;border-radius:12px;padding:12px 14px;margin:12px 0;font-size:14px}
.box b{color:#0f172a}ul{margin:6px 0 0;padding-left:18px}li{margin:4px 0}
.warn{background:#fffbeb;color:#78350f;border:1px solid #fcd34d}
.err{background:#fef2f2;color:#991b1b;border:1px solid #fecaca}
label{display:block;font-size:14px;font-weight:500;color:#0f172a;margin:14px 0 6px}
input{width:100%;min-height:44px;border:1px solid rgba(15,23,42,.2);border-radius:12px;padding:0 14px;font-size:16px}
input[readonly]{background:#f6f4ef;color:#5a6985}
.actions{display:flex;gap:10px;margin-top:20px}
button{flex:1;min-height:46px;border-radius:12px;font-size:15px;font-weight:600;cursor:pointer;border:1px solid rgba(15,23,42,.15);background:#fff;color:#0f172a}
button.primary{background:#c2410c;border-color:#c2410c;color:#fff}
code{font-family:ui-monospace,monospace;font-size:13px}
"""


def _page(title: str, body: str) -> str:
    return (
        "<!doctype html><html lang='es'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        f"<title>{escape(title)} · Probee</title><style>{STYLE}</style></head>"
        f"<body><main><div class='brand'><span class='logo'></span>Probee</div>{body}</main></body></html>"
    )


def render_error_page(message: str) -> str:
    return _page(
        "No se pudo conectar",
        f"<h1>No se pudo conectar el agente</h1><div class='box err'>{escape(message)}</div>"
        "<p>Vuelve a tu agente e intenta conectar de nuevo.</p>",
    )


def render_consent_page(
    client_name: str,
    redirect_uri: str,
    tenant_slug: str | None,
    tenant_name: str | None,
    requested_scope: str | None,
    signed_request: str,
    email: str = "",
    error: str | None = None,
) -> str:
    scopes = [scope for scope in (requested_scope or " ".join(SUPPORTED_SCOPES)).split() if scope in SCOPE_LABELS]
    scope_items = "".join(f"<li>{escape(SCOPE_LABELS[scope])}</li>" for scope in scopes or SUPPORTED_SCOPES)
    warning = ""
    if is_loopback_redirect(redirect_uri):
        warning = (
            "<div class='box warn'>Este agente recibe la autorización en tu propio equipo "
            f"(<code>{escape(redirect_host(redirect_uri))}</code>). Continúa solo si tú lo iniciaste.</div>"
        )
    tenant_field = (
        f"<input id='tenant' name='tenant_slug' value='{escape(tenant_slug)}' readonly>"
        if tenant_slug
        else "<input id='tenant' name='tenant_slug' autocomplete='organization' autocapitalize='none' required>"
    )
    organization = f" de <b>{escape(tenant_name)}</b>" if tenant_name else ""
    error_box = f"<div class='box err' role='alert'>{escape(error)}</div>" if error else ""

    body = f"""
<h1>Conectar un agente</h1>
<p><b>{escape(client_name)}</b> quiere usar Probee{organization} en tu nombre.</p>
<div class='box'>Volverá a <b>{escape(redirect_host(redirect_uri))}</b>.<br>Podrá:<ul>{scope_items}</ul>
Nunca podrá hacer más de lo que te permiten tus permisos, y todo queda en tu registro de actividad.</div>
{warning}{error_box}
<form method='post' action='/oauth/authorize'>
<input type='hidden' name='request' value='{escape(signed_request)}'>
<label for='tenant'>Organización</label>{tenant_field}
<label for='email'>Correo</label><input id='email' name='email' type='email' value='{escape(email)}' autocomplete='username' required>
<label for='password'>Contraseña</label><input id='password' name='password' type='password' autocomplete='current-password' required>
<div class='actions'><button type='submit' name='decision' value='deny' formnovalidate>Cancelar</button>
<button class='primary' type='submit' name='decision' value='allow'>Permitir</button></div>
</form>"""
    return _page("Conectar un agente", body)
