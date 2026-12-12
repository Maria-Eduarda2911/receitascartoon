import os
import re
import time
import socket
import sqlite3
import threading
import unicodedata

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
except ImportError:
    psycopg2 = None
    RealDictCursor = None

from flask import Flask, request, redirect, jsonify, render_template, abort, send_from_directory, Response
from werkzeug.utils import secure_filename

from seed_data import DESENHOS, RECEITAS, CENAS

app = Flask(__name__)

_DB_INIT_LOCK = threading.Lock()
_DB_INITIALIZED = False

MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB
EXTENSOES_UPLOAD_PERMITIDAS = {".jpg", ".jpeg", ".png", ".webp"}
MIME_POR_EXTENSAO = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}


@app.route('/static')
@app.route('/static/')
def pagina_estatica():
    return send_from_directory(app.static_folder, 'index.html')


SQLITE_DB = os.path.join(os.path.dirname(__file__), "receitas.db")


def db_backend():
    if os.getenv("USE_SQLITE") == "1":
        return "sqlite"
    return "postgres"


DB_BACKEND = db_backend()

# Prints dos episódios ficam em static/images/cenas/<slug-do-titulo>.<ext>
CENAS_DIR = os.path.join(os.path.dirname(__file__), "static", "images", "cenas")
STATIC_IMAGES_DIR = os.path.join(os.path.dirname(__file__), "static", "images")
UPLOAD_IMAGES_DIR = os.path.join(STATIC_IMAGES_DIR, "manual")
EXTENSOES_CENA = ("jpg", "jpeg", "png", "webp")
EXTENSOES_IMAGEM = ("jpg", "jpeg", "png", "webp", "svg", "gif")


def slugify(texto):
    """'Hambúrguer de Siri' -> 'hamburguer-de-siri' (nome do arquivo da cena)."""
    ascii_ = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_.lower()).strip("-")


# Mesmos dados de CENAS, mas indexados pelo slug (ignora maiúsculas e acentos).
CENAS_POR_SLUG = {slugify(titulo): cena for titulo, cena in CENAS.items()}


def listar_imagens_disponiveis():
    """Lista imagens já salvas em /static/images para uso no cadastro."""
    imagens = []
    for raiz, _, arquivos in os.walk(STATIC_IMAGES_DIR):
        for nome in sorted(arquivos):
            ext = nome.rsplit(".", 1)[-1].lower()
            if ext not in EXTENSOES_IMAGEM:
                continue
            caminho = os.path.relpath(os.path.join(raiz, nome), os.path.join(os.path.dirname(__file__), "static"))
            imagens.append("/" + caminho.replace(os.sep, "/"))
    return sorted(set(imagens))


def normalizar_imagem_url(imagem):
    """Normaliza uma referência de imagem interna para URL válida."""
    if not imagem:
        return None
    valor = imagem.strip().replace("\\", "/")
    if not valor:
        return None

    # URL gerada pelo endpoint de imagem persistida na base de dados
    if re.fullmatch(r"/receita/\d+/imagem", valor):
        return valor

    if valor.startswith("/"):
        valor = valor.lstrip("/")
    if valor.startswith("static/"):
        valor = valor[len("static/"):]
    caminho = os.path.join("static", valor)
    abs_path = os.path.join(os.path.dirname(__file__), caminho)
    if os.path.isfile(abs_path):
        return "/" + caminho.replace(os.sep, "/")

    for raiz, _, arquivos in os.walk(STATIC_IMAGES_DIR):
        if valor in arquivos:
            rel = os.path.relpath(os.path.join(raiz, valor), os.path.join(os.path.dirname(__file__), "static"))
            return "/" + rel.replace(os.sep, "/")
    return None


def extrair_imagem_upload(arquivo):
    """Lê e valida um ficheiro de imagem enviado pelo formulário para guardar na base de dados.
    Retorna (dados_bytes, mime_type, erro_msg)."""
    if not arquivo or not getattr(arquivo, "filename", None):
        return None, None, None

    nome_original = secure_filename(arquivo.filename)
    if not nome_original:
        return None, None, "Nome de ficheiro de imagem inválido."

    ext = os.path.splitext(nome_original)[1].lower()
    if ext not in EXTENSOES_UPLOAD_PERMITIDAS:
        return None, None, "Formato de imagem não suportado. Use JPG, PNG ou WebP."

    dados = arquivo.read()
    if not dados:
        return None, None, "O ficheiro de imagem enviado está vazio."

    if len(dados) > MAX_UPLOAD_BYTES:
        return None, None, "A imagem excede o limite máximo de 5 MB."

    mime_type = MIME_POR_EXTENSAO.get(ext) or (arquivo.mimetype if getattr(arquivo, "mimetype", "").startswith("image/") else "image/jpeg")
    return dados, mime_type, None


def salvar_imagem_upload(arquivo, titulo):
    """Compatibilidade retroativa: guarda um ficheiro de imagem na pasta estática se necessário."""
    dados, _mime, erro = extrair_imagem_upload(arquivo)
    if erro or not dados:
        return None

    ext = os.path.splitext(secure_filename(arquivo.filename))[1].lower()
    os.makedirs(UPLOAD_IMAGES_DIR, exist_ok=True)
    nome_final = "%s%s" % (slugify(titulo), ext)
    caminho = os.path.join(UPLOAD_IMAGES_DIR, nome_final)
    if os.path.exists(caminho):
        base, ext2 = os.path.splitext(nome_final)
        contador = 1
        while os.path.exists(os.path.join(UPLOAD_IMAGES_DIR, "%s-%d%s" % (base, contador, ext2))):
            contador += 1
        nome_final = "%s-%d%s" % (base, contador, ext2)
        caminho = os.path.join(UPLOAD_IMAGES_DIR, nome_final)

    with open(caminho, "wb") as fp:
        fp.write(dados)
    return "/static/images/manual/%s" % nome_final


def imagem_receita(titulo, imagem=None):
    """URL da imagem da receita, preferindo a pasta de cenas e depois os assets do static."""
    url = normalizar_imagem_url(imagem) if imagem else None
    if url:
        return url

    slug = slugify(titulo)
    title_tokens = {p for p in re.split(r"[^a-z0-9]+", slug) if p}

    for ext in EXTENSOES_CENA:
        if os.path.isfile(os.path.join(CENAS_DIR, "%s.%s" % (slug, ext))):
            return "/static/images/cenas/%s.%s" % (slug, ext)

    for raiz, _, arquivos in os.walk(STATIC_IMAGES_DIR):
        for nome in sorted(arquivos):
            ext = nome.rsplit(".", 1)[-1].lower()
            if ext not in EXTENSOES_IMAGEM:
                continue
            stem = os.path.splitext(nome)[0]
            stem_tokens = {p for p in re.split(r"[^a-z0-9]+", slugify(stem)) if p}
            if not stem_tokens:
                continue
            if stem_tokens & title_tokens or stem_tokens.issubset(title_tokens) or title_tokens.issubset(stem_tokens):
                static_root = os.path.join(os.path.dirname(__file__), "static")
                caminho_absoluto = os.path.abspath(os.path.join(raiz, nome))
                try:
                    if os.path.commonpath([os.path.abspath(static_root), caminho_absoluto]) == os.path.abspath(static_root):
                        rel = os.path.relpath(caminho_absoluto, static_root)
                        return "/static/" + rel.replace(os.sep, "/")
                except ValueError:
                    pass
                return "/static/images/%s" % nome

    return None


def com_cena(r):
    """Anexa à receita a imagem da cena (ou None) e os dados do episódio."""
    if r.get("imagem_dados"):
        r["imagem"] = "/receita/%d/imagem" % r["id"]
    else:
        r["imagem"] = normalizar_imagem_url(r.get("imagem")) or imagem_receita(r["titulo"])
    cena = dict(CENAS_POR_SLUG.get(slugify(r["titulo"])) or {})
    episodio = (r.get("episodio") or "").strip()
    if episodio:  # o episódio digitado no formulário vence o do seed_data
        cena["episodio"] = episodio
    r["cena"] = cena if cena.get("episodio") else None
    return r


def conectar():
    if DB_BACKEND == "sqlite":
        con = sqlite3.connect(SQLITE_DB)
        con.row_factory = sqlite3.Row
        return con

    if psycopg2 is None:
        raise RuntimeError("psycopg2 não está instalado para conectar ao PostgreSQL.")

    return psycopg2.connect(
        host=os.getenv("DB_HOST", "postgres"),
        dbname=os.getenv("DB_NAME", "receitas"),
        user=os.getenv("DB_USER", "receitas"),
        password=os.getenv("DB_PASSWORD", "receitas123"),
        connect_timeout=3,
    )


def adaptar_sql_sqlite(sql, params=None):
    if params is None:
        params = ()
    query = sql.replace("ILIKE", "LIKE")
    query = query.replace("%s", "?")
    return query, tuple(params)


def _preparar_parametros_postgres(params):
    if params is None or psycopg2 is None:
        return params
    convertidos = []
    for p in params:
        if isinstance(p, (bytes, bytearray, memoryview)):
            convertidos.append(psycopg2.Binary(bytes(p)))
        else:
            convertidos.append(p)
    return tuple(convertidos)


def consulta(sql, params=None, buscar=False):
    con = conectar()
    try:
        if DB_BACKEND == "sqlite":
            sql, params = adaptar_sql_sqlite(sql, params)
            with con:
                cur = con.cursor()
                cur.execute(sql, params or ())
                if buscar:
                    return [dict(row) for row in cur.fetchall()]
                return None

        pg_params = _preparar_parametros_postgres(params)
        with con:
            with con.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(sql, pg_params)
                if buscar:
                    return cur.fetchall()
    finally:
        con.close()


def obter_ou_criar_desenho(desenho_id=None, nome=None, emoji=None, cor=None):
    """Retorna o id do desenho selecionado ou cria/atualiza um novo se houver nome."""
    nome = (nome or "").strip()
    cor_limpa = (cor or "").strip()
    if nome:
        existente = consulta("SELECT id FROM desenhos WHERE LOWER(nome) = LOWER(%s)", (nome,), buscar=True)
        if existente:
            did = existente[0]["id"]
            if cor_limpa:
                consulta("UPDATE desenhos SET cor = %s WHERE id = %s", (cor_limpa, did), buscar=False)
            return did
        default_emoji = ""
        default_cor = cor_limpa or "#7c3aed"
        consulta(
            "INSERT INTO desenhos (nome, emoji, cor) VALUES (%s, %s, %s)",
            (nome, default_emoji, default_cor),
            buscar=False,
        )
        existente = consulta("SELECT id FROM desenhos WHERE LOWER(nome) = LOWER(%s)", (nome,), buscar=True)
        if existente:
            return existente[0]["id"]

    if desenho_id is None or str(desenho_id).strip() == "":
        return None
    try:
        did = int(desenho_id)
        if cor_limpa:
            consulta("UPDATE desenhos SET cor = %s WHERE id = %s", (cor_limpa, did), buscar=False)
        return did
    except (TypeError, ValueError):
        return None


def iniciar_banco():
    """Cria tabelas e carrega o catálogo apenas quando o banco está vazio.
    Isso evita que receitas removidas voltem ao reiniciar o app."""
    global _DB_INITIALIZED
    for _ in range(40):
        try:
            con = conectar()
            try:
                with con:
                    cur = con.cursor()
                    if DB_BACKEND == "postgres":
                        cur.execute("SELECT pg_advisory_xact_lock(42)")
                        cur.execute("""CREATE TABLE IF NOT EXISTS desenhos (
                                        id SERIAL PRIMARY KEY,
                                        nome TEXT UNIQUE NOT NULL,
                                        emoji TEXT NOT NULL DEFAULT '',
                                        cor TEXT NOT NULL)""")
                        cur.execute("""CREATE TABLE IF NOT EXISTS receitas (
                                        id SERIAL PRIMARY KEY,
                                        desenho_id INT NOT NULL REFERENCES desenhos(id),
                                        titulo TEXT UNIQUE NOT NULL,
                                        descricao TEXT NOT NULL,
                                        tempo_min INT NOT NULL,
                                        porcoes INT NOT NULL,
                                        dificuldade TEXT NOT NULL,
                                        ingredientes TEXT NOT NULL,
                                        preparo TEXT NOT NULL,
                                        imagem TEXT,
                                        imagem_dados BYTEA,
                                        imagem_mime TEXT,
                                        episodio TEXT,
                                        curtidas INT NOT NULL DEFAULT 0)""")
                    else:
                        cur.execute("""CREATE TABLE IF NOT EXISTS desenhos (
                                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                                        nome TEXT UNIQUE NOT NULL,
                                        emoji TEXT NOT NULL DEFAULT '',
                                        cor TEXT NOT NULL)""")
                        cur.execute("""CREATE TABLE IF NOT EXISTS receitas (
                                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                                        desenho_id INTEGER NOT NULL,
                                        titulo TEXT UNIQUE NOT NULL,
                                        descricao TEXT NOT NULL,
                                        tempo_min INTEGER NOT NULL,
                                        porcoes INTEGER NOT NULL,
                                        dificuldade TEXT NOT NULL,
                                        ingredientes TEXT NOT NULL,
                                        preparo TEXT NOT NULL,
                                        imagem TEXT,
                                        imagem_dados BLOB,
                                        imagem_mime TEXT,
                                        episodio TEXT,
                                        curtidas INTEGER NOT NULL DEFAULT 0,
                                        FOREIGN KEY(desenho_id) REFERENCES desenhos(id))""")

                    if DB_BACKEND == "postgres":
                        cur.execute("ALTER TABLE receitas ADD COLUMN IF NOT EXISTS imagem TEXT")
                        cur.execute("ALTER TABLE receitas ADD COLUMN IF NOT EXISTS imagem_dados BYTEA")
                        cur.execute("ALTER TABLE receitas ADD COLUMN IF NOT EXISTS imagem_mime TEXT")
                        cur.execute("ALTER TABLE receitas ADD COLUMN IF NOT EXISTS episodio TEXT")
                    else:
                        for coluna, tipo in (("imagem", "TEXT"), ("imagem_dados", "BLOB"), ("imagem_mime", "TEXT"), ("episodio", "TEXT")):
                            try:
                                cur.execute("ALTER TABLE receitas ADD COLUMN %s %s" % (coluna, tipo))
                            except sqlite3.OperationalError:
                                pass

                    # Migração: "Média" virou "Médio" nas receitas já salvas e limpa emojis das categorias
                    if DB_BACKEND == "postgres":
                        cur.execute("UPDATE receitas SET dificuldade = %s WHERE dificuldade = %s", ("Médio", "Média"))
                    else:
                        cur.execute("UPDATE receitas SET dificuldade = ? WHERE dificuldade = ?", ("Médio", "Média"))
                    cur.execute("UPDATE desenhos SET emoji = '' WHERE emoji <> ''")

                    cur.execute("SELECT COUNT(*) FROM desenhos")
                    total_desenhos = cur.fetchone()[0]
                    cur.execute("SELECT COUNT(*) FROM receitas")
                    total_receitas = cur.fetchone()[0]
                    if total_desenhos > 0 or total_receitas > 0:
                        _DB_INITIALIZED = True
                        return

                    if DB_BACKEND == "sqlite":
                        for nome, _emoji, cor in DESENHOS:
                            cur.execute("INSERT OR IGNORE INTO desenhos (nome, emoji, cor) VALUES (?, ?, ?)",
                                        (nome, "", cor))
                        for r in RECEITAS:
                            cur.execute(
                                "INSERT OR IGNORE INTO receitas (desenho_id, titulo, descricao, tempo_min, "
                                "porcoes, dificuldade, ingredientes, preparo) "
                                "VALUES ((SELECT id FROM desenhos WHERE nome = ?), ?, ?, ?, ?, ?, ?, ?)",
                                (r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]))
                    else:
                        for nome, _emoji, cor in DESENHOS:
                            cur.execute("INSERT INTO desenhos (nome, emoji, cor) VALUES (%s,%s,%s) "
                                        "ON CONFLICT (nome) DO NOTHING", (nome, "", cor))
                        for r in RECEITAS:
                            cur.execute(
                                "INSERT INTO receitas (desenho_id, titulo, descricao, tempo_min, "
                                "porcoes, dificuldade, ingredientes, preparo) "
                                "VALUES ((SELECT id FROM desenhos WHERE nome=%s), %s,%s,%s,%s,%s,%s,%s) "
                                "ON CONFLICT (titulo) DO NOTHING", r)
            finally:
                con.close()
            _DB_INITIALIZED = True
            return
        except Exception:
            time.sleep(2)


def garantir_banco_em_background():
    """Executa iniciar_banco() sem bloquear a subida dos workers do Gunicorn."""
    if _DB_INITIALIZED:
        return

    def _runner():
        with _DB_INIT_LOCK:
            if _DB_INITIALIZED:
                return
            try:
                iniciar_banco()
            except Exception as exc:
                app.logger.warning("Falha ao inicializar o banco em background: %s", exc)

    threading.Thread(target=_runner, daemon=True).start()


@app.context_processor
def globais():
    return {"pod": socket.gethostname()}


@app.route("/")
def index():
    q = request.args.get("q", "").strip()
    d = request.args.get("desenho", "")
    sql = ("SELECT r.id, r.desenho_id, r.titulo, r.descricao, r.tempo_min, r.porcoes, "
           "r.dificuldade, r.ingredientes, r.preparo, r.imagem, r.episodio, r.curtidas, "
           "(r.imagem_dados IS NOT NULL) AS tem_imagem_db, "
           "d.nome AS desenho, d.emoji, d.cor FROM receitas r "
           "JOIN desenhos d ON d.id = r.desenho_id WHERE 1=1")
    params = []
    if q:
        if DB_BACKEND == "sqlite":
            sql += " AND (LOWER(r.titulo) LIKE LOWER(?) OR LOWER(r.descricao) LIKE LOWER(?))"
        else:
            sql += " AND (r.titulo ILIKE %s OR r.descricao ILIKE %s)"
        params += ["%" + q + "%", "%" + q + "%"]
    if d.isdigit():
        sql += " AND d.id = %s"
        params.append(int(d))
    sql += " ORDER BY d.nome, r.titulo"
    receitas = consulta(sql, tuple(params), buscar=True)
    for r in receitas:
        if r.get("tem_imagem_db"):
            r["imagem_dados"] = True
        com_cena(r)
    desenhos = consulta("SELECT * FROM desenhos ORDER BY nome", buscar=True)
    return render_template("index.html", receitas=receitas, desenhos=desenhos, q=q, d=d)


@app.route("/receita/<int:rid>/imagem")
def receita_imagem(rid):
    rows = consulta(
        "SELECT imagem_dados, imagem_mime FROM receitas WHERE id = %s",
        (rid,),
        buscar=True,
    )
    if not rows or not rows[0].get("imagem_dados"):
        abort(404)
    dados = rows[0]["imagem_dados"]
    if isinstance(dados, memoryview):
        dados = bytes(dados)
    mime = rows[0].get("imagem_mime") or "image/jpeg"
    resp = Response(dados, mimetype=mime)
    resp.headers["Cache-Control"] = "public, max-age=3600"
    return resp


@app.route("/receita/<int:rid>")
def receita(rid):
    rows = consulta(
        "SELECT r.id, r.desenho_id, r.titulo, r.descricao, r.tempo_min, r.porcoes, "
        "r.dificuldade, r.ingredientes, r.preparo, r.imagem, r.episodio, r.curtidas, "
        "(r.imagem_dados IS NOT NULL) AS tem_imagem_db, "
        "d.nome AS desenho, d.emoji, d.cor FROM receitas r "
        "JOIN desenhos d ON d.id = r.desenho_id WHERE r.id = %s",
        (rid,),
        buscar=True,
    )
    if not rows:
        abort(404)
    row = dict(rows[0])
    if row.get("tem_imagem_db"):
        row["imagem_dados"] = True
    r = com_cena(row)
    return render_template("receita.html", r=r,
                           ingredientes=r["ingredientes"].splitlines(),
                           passos=r["preparo"].splitlines())


@app.route("/receita/<int:rid>/curtir", methods=["POST"])
def curtir(rid):
    consulta("UPDATE receitas SET curtidas = curtidas + 1 WHERE id = %s", (rid,))
    return redirect("/receita/%d" % rid)


@app.route("/receita/<int:rid>/remover", methods=["POST"])
def remover_receita(rid):
    receita = consulta(
        "SELECT r.*, d.id AS desenho_id, d.nome AS desenho FROM receitas r JOIN desenhos d ON d.id = r.desenho_id WHERE r.id = %s",
        (rid,),
        buscar=True,
    )
    if not receita:
        abort(404)

    desenho_id = receita[0]["desenho_id"]
    consulta("DELETE FROM receitas WHERE id = %s", (rid,))

    restante = consulta(
        "SELECT id FROM receitas WHERE desenho_id = %s LIMIT 1",
        (desenho_id,),
        buscar=True,
    )
    if not restante:
        consulta("DELETE FROM desenhos WHERE id = %s", (desenho_id,))

    return redirect("/")


@app.route("/nova", methods=["GET", "POST"])
def nova():
    if request.method == "POST":
        f = request.form
        titulo = f["titulo"].strip()
        desenho_id = obter_ou_criar_desenho(
            f.get("desenho_id"),
            f.get("novo_desenho"),
            "",
            f.get("nova_cor"),
        )
        if desenho_id is None:
            desenhos = consulta("SELECT * FROM desenhos ORDER BY nome", buscar=True)
            return render_template(
                "nova.html",
                desenhos=desenhos,
                imagens_disponiveis=listar_imagens_disponiveis(),
                erro="Selecione um desenho existente ou crie um novo.",
            )

        imagem_bytes, imagem_mime, erro_upload = extrair_imagem_upload(request.files.get("arquivo_imagem"))
        if erro_upload:
            desenhos = consulta("SELECT * FROM desenhos ORDER BY nome", buscar=True)
            return render_template(
                "nova.html",
                desenhos=desenhos,
                imagens_disponiveis=listar_imagens_disponiveis(),
                erro=erro_upload,
            )

        if imagem_bytes:
            imagem_url = None  # será definido como /receita/<id>/imagem após inserir
        else:
            imagem_url = normalizar_imagem_url(f.get("imagem")) or imagem_receita(titulo)

        if DB_BACKEND == "sqlite":
            consulta(
                "INSERT INTO receitas (desenho_id, titulo, descricao, tempo_min, porcoes, "
                "dificuldade, ingredientes, preparo, imagem, imagem_dados, imagem_mime, episodio) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (desenho_id, titulo, f["descricao"].strip(),
                 max(1, int(f["tempo_min"])), max(1, int(f["porcoes"])), f["dificuldade"],
                 f["ingredientes"].strip(), f["preparo"].strip(), imagem_url,
                 sqlite3.Binary(imagem_bytes) if imagem_bytes else None, imagem_mime,
                 f.get("episodio", "").strip() or None), buscar=False)
            row = consulta("SELECT id FROM receitas ORDER BY id DESC LIMIT 1", buscar=True)
            novo_id = row[0]["id"]
            if imagem_bytes:
                url_db = "/receita/%d/imagem" % novo_id
                consulta("UPDATE receitas SET imagem = ? WHERE id = ?", (url_db, novo_id), buscar=False)
            return redirect("/receita/%d" % novo_id)

        rows = consulta(
            "INSERT INTO receitas (desenho_id, titulo, descricao, tempo_min, porcoes, "
            "dificuldade, ingredientes, preparo, imagem, imagem_dados, imagem_mime, episodio) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id",
            (desenho_id, titulo, f["descricao"].strip(),
             max(1, int(f["tempo_min"])), max(1, int(f["porcoes"])), f["dificuldade"],
             f["ingredientes"].strip(), f["preparo"].strip(), imagem_url,
             imagem_bytes, imagem_mime,
             f.get("episodio", "").strip() or None), buscar=True)
        novo_id = rows[0]["id"]
        if imagem_bytes:
            url_db = "/receita/%d/imagem" % novo_id
            consulta("UPDATE receitas SET imagem = %s WHERE id = %s", (url_db, novo_id), buscar=False)
        return redirect("/receita/%d" % novo_id)
    desenhos = consulta("SELECT * FROM desenhos ORDER BY nome", buscar=True)
    return render_template("nova.html", desenhos=desenhos, imagens_disponiveis=listar_imagens_disponiveis())


@app.route("/api/desenhos", methods=["POST"])
def api_criar_desenho():
    """Cria (ou reaproveita) uma categoria de desenho; usado pelo botão "Adicionar"."""
    dados = request.get_json(silent=True) or request.form
    nome = (dados.get("nome") or "").strip()
    if not nome:
        return jsonify(erro="Informe o nome do desenho."), 400
    desenho_id = obter_ou_criar_desenho(None, nome, "", dados.get("cor"))
    linha = consulta("SELECT id, nome, emoji, cor FROM desenhos WHERE id = %s", (desenho_id,), buscar=True)
    return jsonify(dict(linha[0])), 201


@app.route("/receita/<int:rid>/editar", methods=["GET", "POST"])
def editar_receita(rid):
    rows = consulta(
        "SELECT r.id, r.desenho_id, r.titulo, r.descricao, r.tempo_min, r.porcoes, "
        "r.dificuldade, r.ingredientes, r.preparo, r.imagem, r.imagem_mime, r.episodio, r.curtidas, "
        "(r.imagem_dados IS NOT NULL) AS tem_imagem_db, "
        "d.nome AS desenho, d.emoji, d.cor FROM receitas r "
        "JOIN desenhos d ON d.id = r.desenho_id WHERE r.id = %s",
        (rid,),
        buscar=True,
    )
    if not rows:
        abort(404)
    receita = dict(rows[0])

    if request.method == "POST":
        f = request.form
        titulo = f["titulo"].strip()
        desenho_id = obter_ou_criar_desenho(
            f.get("desenho_id"),
            f.get("novo_desenho"),
            "",
            f.get("nova_cor"),
        )
        if desenho_id is None:
            desenhos = consulta("SELECT * FROM desenhos ORDER BY nome", buscar=True)
            return render_template(
                "nova.html",
                desenhos=desenhos,
                imagens_disponiveis=listar_imagens_disponiveis(),
                receita=receita,
                editando=True,
                erro="Selecione um desenho existente ou crie um novo.",
            )

        imagem_bytes, imagem_mime, erro_upload = extrair_imagem_upload(request.files.get("arquivo_imagem"))
        if erro_upload:
            desenhos = consulta("SELECT * FROM desenhos ORDER BY nome", buscar=True)
            return render_template(
                "nova.html",
                desenhos=desenhos,
                imagens_disponiveis=listar_imagens_disponiveis(),
                receita=receita,
                editando=True,
                erro=erro_upload,
            )

        if imagem_bytes:
            imagem_url = "/receita/%d/imagem" % rid
            if DB_BACKEND == "sqlite":
                consulta(
                    "UPDATE receitas SET desenho_id = ?, titulo = ?, descricao = ?, tempo_min = ?, "
                    "porcoes = ?, dificuldade = ?, ingredientes = ?, preparo = ?, imagem = ?, "
                    "imagem_dados = ?, imagem_mime = ?, episodio = ? WHERE id = ?",
                    (desenho_id, titulo, f["descricao"].strip(),
                     max(1, int(f["tempo_min"])), max(1, int(f["porcoes"])), f["dificuldade"],
                     f["ingredientes"].strip(), f["preparo"].strip(), imagem_url,
                     sqlite3.Binary(imagem_bytes), imagem_mime,
                     f.get("episodio", "").strip() or None, rid),
                    buscar=False,
                )
            else:
                consulta(
                    "UPDATE receitas SET desenho_id = %s, titulo = %s, descricao = %s, tempo_min = %s, "
                    "porcoes = %s, dificuldade = %s, ingredientes = %s, preparo = %s, imagem = %s, "
                    "imagem_dados = %s, imagem_mime = %s, episodio = %s WHERE id = %s",
                    (desenho_id, titulo, f["descricao"].strip(),
                     max(1, int(f["tempo_min"])), max(1, int(f["porcoes"])), f["dificuldade"],
                     f["ingredientes"].strip(), f["preparo"].strip(), imagem_url,
                     imagem_bytes, imagem_mime,
                     f.get("episodio", "").strip() or None, rid),
                    buscar=False,
                )
        else:
            imagem_url = normalizar_imagem_url(f.get("imagem")) or imagem_receita(titulo, receita.get("imagem"))
            if DB_BACKEND == "sqlite":
                consulta(
                    "UPDATE receitas SET desenho_id = ?, titulo = ?, descricao = ?, tempo_min = ?, "
                    "porcoes = ?, dificuldade = ?, ingredientes = ?, preparo = ?, imagem = ?, episodio = ? WHERE id = ?",
                    (desenho_id, titulo, f["descricao"].strip(),
                     max(1, int(f["tempo_min"])), max(1, int(f["porcoes"])), f["dificuldade"],
                     f["ingredientes"].strip(), f["preparo"].strip(), imagem_url,
                     f.get("episodio", "").strip() or None, rid),
                    buscar=False,
                )
            else:
                consulta(
                    "UPDATE receitas SET desenho_id = %s, titulo = %s, descricao = %s, tempo_min = %s, "
                    "porcoes = %s, dificuldade = %s, ingredientes = %s, preparo = %s, imagem = %s, episodio = %s WHERE id = %s",
                    (desenho_id, titulo, f["descricao"].strip(),
                     max(1, int(f["tempo_min"])), max(1, int(f["porcoes"])), f["dificuldade"],
                     f["ingredientes"].strip(), f["preparo"].strip(), imagem_url,
                     f.get("episodio", "").strip() or None, rid),
                    buscar=False,
                )
        return redirect("/receita/%d" % rid)

    desenhos = consulta("SELECT * FROM desenhos ORDER BY nome", buscar=True)
    return render_template(
        "nova.html",
        desenhos=desenhos,
        imagens_disponiveis=listar_imagens_disponiveis(),
        receita=receita,
        editando=True,
    )


@app.errorhandler(404)
def nao_encontrado(_erro):
    return render_template("404.html"), 404


@app.route("/api/receitas")
def api_receitas():
    dados = consulta("SELECT r.id, r.titulo, d.nome AS desenho, r.tempo_min, r.porcoes, "
                     "r.dificuldade, r.curtidas FROM receitas r JOIN desenhos d "
                     "ON d.id = r.desenho_id ORDER BY r.id", buscar=True)
    return jsonify(dados)


@app.route("/healthz")
def healthz():
    """Liveness/readiness sem tocar no banco: um failover do PostgreSQL não deve reiniciar os pods."""
    return "ok", 200


@app.route("/health")
def health():
    garantir_banco_em_background()
    try:
        con = conectar()
        con.close()
        return "ok", 200
    except Exception as e:
        return f"database error: {str(e)}", 500


garantir_banco_em_background()