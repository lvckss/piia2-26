"""Spec 32 v1.7 AC-013: Compose aislado, paquete de lectura y vectores guardados.

Plan: entregas/cu-19-interpretacion-danos/specs/32-rag-normativa.md.
Requiere Linux, Docker, entorno rag-setup e índice original disponible en solo lectura.
No modifica ese índice ni llama a proveedores. --execute autoriza el proyecto temporal.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import sysconfig
import tempfile
import uuid


CHECK = r'''
import hashlib,json,os,sys
from pathlib import Path
import psycopg
from corpus_normativa import load_corpus
from normativa_rag import MODELS,EmbeddingBatch,IndexStore,NormativaRetriever
assert not os.environ.get('OPENAI_API_KEY'), 'La prueba no necesita claves del proveedor'
phase=sys.argv[1]
for target in ('/package/docs','/package/data'):
 mount=next(line.split() for line in Path('/proc/mounts').read_text().splitlines() if line.split()[1]==target)
 assert 'ro' in mount[3].split(','), 'El paquete no está montado en lectura'
corpus=load_corpus(Path('/package'))
saved=json.loads(Path('/checks/vectors.json').read_text())
assert corpus.hash==saved['corpus_sha256']
class CorpusCache:
 def embed(self,texts,model):
  return EmbeddingBatch([saved['corpus'][hashlib.sha256(t.encode()).hexdigest()] for t in texts],0)
class QueryCache:
 def embed(self,texts,model):
  assert texts==[saved['question']['pregunta']]
  return EmbeddingBatch([saved['query_vector']],0)
options='-c default_transaction_read_only=on' if phase=='verify' else ''
with psycopg.connect(os.environ['DATABASE_URL'],autocommit=True,options=options) as connection:
 if phase=='index':
  assert connection.execute("SELECT to_regclass('rag.generations')").fetchone()[0] is None
  IndexStore(connection).index(corpus,MODELS['small'],CorpusCache(),execute=True)
  repeated=IndexStore(connection).index(corpus,MODELS['small'],None,execute=True)
  assert repeated['api_calls']==0 and repeated['new_embeddings']==0
 query=saved['question']
 results=NormativaRetriever(connection,QueryCache(),MODELS['small']).search(query['pregunta'],4,query['poliza_id'])
 assert results==query['results'], 'La consulta difiere del snapshot'
 count=connection.execute('SELECT count(*) FROM rag.generation_fragments').fetchone()[0]
 assert count==saved['fragment_count']
 print(json.dumps({'phase':phase,'package_mount_read_only':True,'documents':len(corpus.documents),
  'fragments':count,'query_matches_snapshot':True,'python':sys.version.split()[0],
  'postgres':connection.execute('SHOW server_version').fetchone()[0],
  'pgvector':connection.execute("SELECT extversion FROM pg_extension WHERE extname='vector'").fetchone()[0]}))
'''


def check(package, evidence):
    import psycopg
    from configuracion_rag import load_environment
    from corpus_normativa import load_corpus

    if sys.platform != "linux":
        raise ValueError("Esta comprobación documenta el perfil Linux; no ejecuta Windows/macOS")
    case = Path(__file__).resolve().parents[3]
    component = Path(__file__).resolve().parent
    load_environment()
    corpus = load_corpus(package)
    record = json.loads((evidence / "resultados.json").read_text(encoding="utf-8"))
    queries = json.loads((evidence / "vectores-small.json").read_text(encoding="utf-8"))
    if corpus.hash != record["corpus_sha256"]:
        raise ValueError("Corpus distinto del evaluado")
    first = record["models"]["small"]["benchmark"][0]
    query_vector = queries["vectors"][queries["texts"].index(first["pregunta"])]
    needed = {f.input_hash for f in corpus.fragments}
    with psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=5,
                         options="-c default_transaction_read_only=on") as source:
        assert source.execute("SHOW transaction_read_only").fetchone()[0] == "on"
        before = source.execute("SELECT model,generation_id FROM rag.active_generations ORDER BY model").fetchall()
        cache = {h: json.loads(v) for h, v in source.execute(
            "SELECT input_hash,embedding::text FROM rag.embeddings WHERE model=%s",
            ("text-embedding-3-small",)) if h in needed}
    if set(cache) != needed:
        raise ValueError("Faltan vectores guardados; esta prueba no genera embeddings")

    project = "cu19-close32-" + uuid.uuid4().hex[:8]
    password = secrets.token_urlsafe(24)
    image = f"python:{sys.version_info.major}.{sys.version_info.minor}-slim"
    with tempfile.TemporaryDirectory(prefix=project + "-") as temporary:
        root = Path(temporary)
        code = root / "case"
        code_component = code / "app/agentes/agente_recuperacion"
        code_component.mkdir(parents=True)
        for name in ("normativa_rag.py", "corpus_normativa.py", "embeddings_openai.py", "schema_rag.sql"):
            shutil.copyfile(component / name, code_component / name)
        checks = root / "checks"
        checks.mkdir()
        (checks / "check.py").write_text(CHECK, encoding="utf-8")
        data = {"corpus": cache, "query_vector": query_vector, "corpus_sha256": corpus.hash,
                "fragment_count": len(corpus.fragments), "question": {
                    "pregunta": first["pregunta"], "poliza_id": first["poliza_id"],
                    "results": [{k: r[k] for k in ("tema", "extracto", "fuente")} for r in first["results"]]}}
        (checks / "vectors.json").write_text(json.dumps(data), encoding="utf-8")
        envfile = root / "postgres.env"
        envfile.write_text("POSTGRES_PASSWORD=" + password + "\n", encoding="utf-8")
        envfile.chmod(0o600)
        # Resolver los subdirectorios evita enlaces del paquete hacia rutas del anfitrión.
        mounts = [((package / "docs").resolve(), "/package/docs"),
                  ((package / "data").resolve(), "/package/data"),
                  (code, "/case"), (checks, "/checks"),
                  (case / ".cache-rag/tiktoken", "/tiktoken"),
                  (Path(sysconfig.get_paths()["purelib"]), "/deps")]
        override = root / "check.json"
        override.write_text(json.dumps({"services": {"rag-check": {
            "image": image, "environment": {"PYTHONPATH": "/deps:/case/app/agentes/agente_recuperacion",
                "PYTHONDONTWRITEBYTECODE": "1", "TIKTOKEN_CACHE_DIR": "/tiktoken",
                "DATABASE_URL": f"postgresql://postgres:{password}@postgres:5432/cardd_webapp"},
            "volumes": [{"type": "bind", "source": str(source), "target": target, "read_only": True}
                        for source, target in mounts]}}}), encoding="utf-8")
        env = os.environ.copy()
        env.update(POSTGRES_PASSWORD=password, POSTGRES_USER="postgres", POSTGRES_DB="cardd_webapp", POSTGRES_PORT="0")
        command = ["docker", "compose", "--project-name", project, "--env-file", str(envfile),
                   "--file", str(case / "compose.yaml"), "--file", str(override)]
        def compose(*args):
            result = subprocess.run([*command, *args], env=env, text=True, capture_output=True)
            if result.returncode:
                raise RuntimeError(result.stderr.replace(password, "[redacted]")[-6000:])
            return result.stdout.strip()
        try:
            print("Proyecto aislado:", project, flush=True)
            compose("up", "-d", "--wait", "postgres")
            initial = json.loads(compose("run", "--rm", "--no-deps", "rag-check", "python", "/checks/check.py", "index"))
            print("Indexado y consulta desde contenedor, paquete en lectura: OK", flush=True)
            previous = compose("ps", "-q", "postgres")
            compose("up", "-d", "--force-recreate", "--wait", "postgres")
            assert compose("ps", "-q", "postgres") != previous
            restarted = json.loads(compose("run", "--rm", "--no-deps", "rag-check", "python", "/checks/check.py", "verify"))
            digest = subprocess.check_output(["docker", "image", "inspect", image, "--format", "{{json .RepoDigests}}"], text=True)
        finally:
            compose("down", "--volumes", "--remove-orphans")
            print("Contenedores, red y volumen exclusivos de la prueba eliminados.", flush=True)
    with psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=5,
                         options="-c default_transaction_read_only=on") as source:
        assert source.execute("SELECT model,generation_id FROM rag.active_generations ORDER BY model").fetchall() == before
    return {"project": project, "container_image": image, "image_digests": json.loads(digest),
            "checker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "corpus_sha256": corpus.hash, "initial": initial, "after_recreate": restarted,
            "source_generations_unchanged": True, "new_provider_calls": 0,
            "cached_corpus_vectors": len(cache), "host_python": sys.version.split()[0]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true", help="Autorizar recursos Docker temporales")
    parser.add_argument("--package", required=True, type=Path)
    parser.add_argument("--evidence", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not args.execute:
        parser.error("La comprobación requiere --execute; no se ha creado ningún recurso")
    result = check(args.package, args.evidence)
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
