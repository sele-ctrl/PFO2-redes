from flask import Flask, request, jsonify, make_response
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3, base64

app = Flask(__name__)
DB = "pfo2.db"
#-----------------------------------------------------------
# -------------------- DB --------------------
#-----------------------------------------------------------
def init_db():
    with sqlite3.connect(DB) as con:
        cur = con.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario       TEXT UNIQUE NOT NULL,
                password_hash TEXT        NOT NULL
            )
        """)
        con.commit()

def get_user_hash(usuario: str):
    with sqlite3.connect(DB) as con:
        cur = con.cursor()
        cur.execute("SELECT password_hash FROM usuarios WHERE usuario = ?", (usuario,))
        row = cur.fetchone()
        return row[0] if row else None

#-----------------------------------------------------------
#-----------------------------------------------------------
def parse_basic_auth(header: str):
    if not header or not header.startswith("Basic "):
        return None, None
    try:
        raw = base64.b64decode(header.split(" ", 1)[1]).decode("utf-8")
        user, pwd = raw.split(":", 1)
        return user.strip(), pwd
    except Exception:
        return None, None

def require_basic_auth(req):
    user, pwd = parse_basic_auth(req.headers.get("Authorization", ""))
    if not user:
        return None
    hash_ = get_user_hash(user)
    if hash_ and check_password_hash(hash_, pwd):
        return user
    return None

#-----------------------------------------------------------
#---------------------------ENDPOINTS--------------------------------
#-----------------------------------------------------------
@app.post("/registro")
def registro():
    data = request.get_json(silent=True) or {}
    usuario = (data.get("usuario") or "").strip()
    contrasena = data.get("contraseña") or ""

    if not usuario or not contrasena:
        return jsonify(error="Falta 'usuario' o 'contraseña'"), 400

    try:
        with sqlite3.connect(DB) as con:
            cur = con.cursor()
            cur.execute("INSERT INTO usuarios (usuario, password_hash) VALUES (?, ?)",
                        (usuario, generate_password_hash(contrasena)))
            con.commit()
    except sqlite3.IntegrityError:
        return jsonify(error="El usuario ya existe"), 409

    return jsonify(mensaje="Usuario registrado"), 201

@app.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    usuario = (data.get("usuario") or "").strip()
    contrasena = data.get("contraseña") or ""

    hash_ = get_user_hash(usuario)
    if not hash_ or not check_password_hash(hash_, contrasena):
        return jsonify(error="error de credenciales"), 401
    return jsonify(mensaje="Se ha logueado"), 200

@app.get("/tareas")
def tareas():
    user = require_basic_auth(request)
    if not user:
        resp = make_response("Se requiere autenticación", 401)
        resp.headers["WWW-Authenticate"] = 'Basic realm="PFO2"'
        return resp

  #-----------------------------VISUAL------------------------------
    html = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Tareas | PFO2</title>
<style>
  :root {{
    --primary: #6c63ff;
    --bg: #121212;
    --card: #1e1e1e;
    --text: #f5f5f5;
    --muted: #aaaaaa;
    --border: #2d2d2d;
    --ok: #19c37d;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    min-height: 100vh;
    display: grid;
    place-items: center;
    background:
      radial-gradient(60% 80% at 0% 0%, rgba(108,99,255,.15), transparent 60%),
      radial-gradient(60% 80% at 100% 100%, rgba(108,99,255,.15), transparent 60%),
      var(--bg);
    color: var(--text);
    font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
  }}
  .card {{
    width: min(760px, 92vw);
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 28px;
  }}
  .badge {{
    display:inline-block;
    padding: 4px 10px;
    font-size: 12px;
    border-radius: 999px;
    color: var(--primary);
    background: rgba(108,99,255,.12);
    border: 1px solid rgba(108,99,255,.25);
    margin-bottom: 10px;
  }}
  h1 {{
    margin: 6px 0 8px;
    font-size: 28px;
    line-height: 1.2;
    color: var(--text);
  }}
  .ok {{
    color: var(--ok);
    font-weight: 600;
    margin: 6px 0 14px;
  }}
  p {{ margin: 6px 0; color: var(--muted); }}
  .row {{
    margin-top: 14px;
    display: flex; flex-wrap: wrap; gap: 10px;
  }}
  .chip {{
    padding: 6px 12px; font-size: 12px;
    background: #1a1a1a; color: var(--muted);
    border: 1px solid var(--border);
    border-radius: 999px;
  }}
  .cta {{
    margin-top: 18px;
    display:inline-block;
    background: var(--primary);
    color: white;
    padding: 10px 14px;
    border-radius: 10px;
    text-decoration: none;
    font-weight: 600;
    border: none;
  }}
  .cta:hover {{ filter: brightness(1.05); }}
</style>
</head>
<body>
  <main class="card">
    <span class="badge">PFO2</span>
    <h1>Wellcome, {user}</h1>
    <p class="ok">su autenticacion fue correcta</p>
    <p>Entrega n2 de la practica formativa,</p>
    <div class="row">
      <span class="chip">API Flask</span>
      <span class="chip">SQLite</span>
      <span class="chip">Password Hash</span>
      <span class="chip">Basic Auth</span>
    </div>
    <button type="button" class="cta disabled" disabled>Nueva tarea (sin funcionalidad todavía)</button>
</body>
</html>"""
    return html, 200

#-----------------------------------------------------------
#-----------------------------------------------------------
if __name__ == "__main__":
    init_db()
    # host 127.0.0.1
    # port 5000
    app.run(host="127.0.0.1", port=5000, debug=True)
