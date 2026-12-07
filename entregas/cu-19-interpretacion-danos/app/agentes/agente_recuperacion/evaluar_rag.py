"""Evaluación offline de Spec 32 v1.7, AC-009/014; no inicia proveedores."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import time


def resolve_policy(question, policies):
    matches = [p["poliza_id"] for p in policies if p["producto"].casefold() in question.casefold()]
    if len(matches) != 1:
        raise ValueError("La pregunta no identifica un único producto del catálogo")
    return matches[0]


def direct_reference(question, policy_id, policies, fragments):
    product = next(p["producto"] for p in policies if p["poliza_id"] == policy_id)
    text = question.casefold().replace(product.casefold(), "")
    if "cubre" in text or "cobertura" in text:
        sections = ("2.", "3.")
    elif "pérdida total" in text:
        sections = ("5.",)
    elif "franquicia" in text:
        sections = ("2.",)
    elif "taller" in text:
        sections = ("4.",)
    else:
        return []
    return [{"tema": question, "extracto": f.text, "fuente": f.source}
            for f in fragments if f.document.policy_id == policy_id
            and f.section.startswith(sections)][:4]


def evaluate(questions, policies, retrieve, judgements):
    """El gold y los juicios solo se usan al puntuar, después de recuperar."""
    rows = []
    seen = set()
    for q in questions:
        identity = q["id"]
        judgement = judgements.get(identity, {})
        if (identity in seen or type(judgement.get("suficiente")) is not bool
                or not isinstance(judgement.get("motivo"), str) or not judgement["motivo"].strip()):
            raise ValueError("Cada pregunta requiere ID único, juicio booleano y motivo")
        seen.add(identity)
        if q["tipo"] not in {"poliza", "legal"}:
            raise ValueError("Tipo de pregunta desconocido")
        policy = resolve_policy(q["pregunta"], policies) if q["tipo"] == "poliza" else ""
        results = list(retrieve(q["pregunta"], 4, policy))[:4]
        hit = any(r["fuente"].split("#", 1)[0] == q["fuente"] for r in results)
        rows.append({"id": identity, "pregunta": q["pregunta"], "tipo": q["tipo"],
                     "fuentes": [r["fuente"] for r in results],
                     "fragment_ids": [r.get("fragment_id", "") for r in results],
                     "hit_at_4": hit, "suficiente": judgement["suficiente"],
                     "correcta": hit and judgement["suficiente"], "motivo": judgement["motivo"]})
    return rows


def replay(evidence, package):
    """Recalcula métricas y referencia; reutiliza recuperación y juicios de 26-nov.

    No ejecuta la recuperación vectorial otra vez ni genera juicios semánticos.
    Las nueve preguntas legales no entran en la referencia directa.
    """
    from corpus_normativa import load_corpus
    record = json.loads((evidence / "resultados.json").read_text(encoding="utf-8"))
    review = json.loads((evidence / "juicios-humanos.json").read_text(encoding="utf-8"))
    mapping = json.loads((evidence / "mapa_estrategias.json").read_text(encoding="utf-8"))
    corpus = load_corpus(package)
    questions_path = package / "data/preguntas_evaluacion.csv"
    if (corpus.hash != record["corpus_sha256"] or corpus.protocol != record["protocol"]
            or hashlib.sha256(questions_path.read_bytes()).hexdigest() != record["questions_sha256"]
            or record["k"] != 4):
        raise ValueError("Corpus, protocolo, preguntas o k distintos del snapshot evaluado")
    with questions_path.open(encoding="utf-8-sig", newline="") as stream:
        questions = [dict(q, id=i) for i, q in enumerate(csv.DictReader(stream), 1)]
    with (package / "data/polizas.csv").open(encoding="utf-8-sig", newline="") as stream:
        policies = list(csv.DictReader(stream))
    if len(questions) != 25 or sum(q["tipo"] == "poliza" for q in questions) != 16:
        raise ValueError("Se esperan 25 preguntas, 16 de póliza y 9 legales")
    by_id = {q["id"]: q for q in review["questions"]}
    fragments = {f.source: f for f in corpus.fragments}
    summary, all_rows = {}, []
    for strategy in ("small", "large", "reference"):
        label = mapping[strategy]
        selected = [q for q in questions if strategy != "reference" or q["tipo"] == "poliza"]
        judgements = {q["id"]: {"suficiente": by_id[q["id"]]["alternativas"][label]["correcta"],
                               "motivo": by_id[q["id"]]["alternativas"][label]["motivo"]}
                      for q in selected}
        if strategy == "reference":
            def retrieve(question, k, policy):
                return [dict(r, fragment_id=fragments[r["fuente"]].id)
                        for r in direct_reference(question, policy, policies, corpus.fragments)]
        else:
            saved = record["models"][strategy]
            if (saved["dimensions"] != {"small": 1536, "large": 3072}[strategy]
                    or saved["model"] != "text-embedding-3-" + strategy):
                raise ValueError("Modelo o dimensiones incompatibles con el protocolo")
            saved_rows = {r["pregunta"]: r for r in saved["benchmark"]}
            if len(saved_rows) != 25 or len(saved["benchmark"]) != 25:
                raise ValueError("Benchmark incompleto o con preguntas duplicadas")
            def retrieve(question, k, policy):
                row = saved_rows[question]
                if row["poliza_id"] != policy:
                    raise ValueError("Filtro de póliza distinto del snapshot")
                for passage in row["results"]:
                    fragment = fragments[passage["fuente"]]
                    if (passage["fragment_id"] != fragment.id or passage["extracto"] != fragment.text
                            or passage["tema"] != question):
                        raise ValueError("El pasaje guardado no coincide con su fragmento original")
                return row["results"]
        start = time.perf_counter()
        rows = evaluate(selected, policies, retrieve, judgements)
        seconds = time.perf_counter() - start
        if strategy == "reference":
            expected = {r["id"]: r for r in record["reference"]}
            for row in rows:
                if row["fuentes"] != [r["fuente"] for r in expected[row["id"]]["results"]]:
                    raise ValueError("La referencia directa difiere del registro conservado")
        summary[strategy] = {"preguntas": len(rows), "correctas": sum(r["correcta"] for r in rows),
                             "hits": sum(r["hit_at_4"] for r in rows),
                             "fallos": [r["id"] for r in rows if not r["correcta"]],
                             "por_tipo": {kind: {"preguntas": sum(r["tipo"] == kind for r in rows),
                                                   "correctas": sum(r["tipo"] == kind and r["correcta"] for r in rows)}
                                          for kind in ("poliza", "legal")
                                          if any(r["tipo"] == kind for r in rows)}}
        if strategy == "reference":
            summary[strategy].update(segundos_recuperacion_y_puntuacion=seconds, coste_api_usd=0,
                                     legales="No aplica")
        all_rows.extend(dict(r, estrategia=strategy) for r in rows)
    eligible = [name for name in ("small", "large") if summary[name]["correctas"] >= 23]
    selected_model = min(eligible, key=lambda name: (-summary[name]["correctas"],
                         record["models"][name]["estimated_usd"])) if eligible else None
    return {"metodo": review["method"], "revision_humana_independiente": False,
            "nuevas_llamadas_api": 0, "modelo_seleccionado": selected_model,
            "estrategias": summary, "filas": all_rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", required=True, type=Path, help="Copia local de revisión 26-nov")
    parser.add_argument("--package", required=True, type=Path, help="Paquete Plexus original")
    parser.add_argument("--output", type=Path, help="Guardar JSON local; no subir datos ni pasajes")
    args = parser.parse_args()
    result = replay(args.evidence, args.package)
    if args.output:
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "filas"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
