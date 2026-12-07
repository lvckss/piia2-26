"""Spec 32 v1.7 AC-009/014: evaluador y referencia, sin BD, red ni clave.

Plan: entregas/cu-19-interpretacion-danos/specs/32-rag-normativa.md.
Continuación: https://github.com/lvckss/piia2-26/issues/32#issuecomment-7480502926.
"""
from types import SimpleNamespace
import unittest

from evaluar_rag import direct_reference, evaluate, resolve_policy


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.policies = [{"poliza_id": "P1", "producto": "Terceros Básico"},
                         {"poliza_id": "P2", "producto": "Todo Riesgo"}]

    def test_ac014_product_is_resolved_without_gold(self):
        self.assertEqual(resolve_policy("¿Terceros Básico cubre colisión?", self.policies), "P1")
        with self.assertRaises(ValueError):
            resolve_policy("¿Qué cubre un producto inexistente?", self.policies)
        with self.assertRaises(ValueError):
            resolve_policy("Terceros Básico y Todo Riesgo", self.policies)

    def test_ac014_reference_excludes_other_policies_and_limits_four_sections(self):
        fragments = [SimpleNamespace(document=SimpleNamespace(policy_id=p), section=s,
                        text=f"{p}:{s}", source=f"{p}/{i}")
                     for p in ("P2", "P1") for i, s in enumerate(
                         ["2.1 RC", "2.2 Lunas", "2.3 Daños", "3. Exclusiones", "3.2 Más", "5. Pérdida total"])]
        results = direct_reference("¿Terceros Básico cubre lunas?", "P1", self.policies, fragments)
        self.assertEqual([r["extracto"] for r in results],
                         ["P1:2.1 RC", "P1:2.2 Lunas", "P1:2.3 Daños", "P1:3. Exclusiones"])
        self.assertTrue(all(set(r) == {"tema", "extracto", "fuente"} for r in results))
        results = direct_reference("¿Terceros Básico tiene pérdida total?", "P1", self.policies, fragments)
        self.assertEqual([r["extracto"] for r in results], ["P1:5. Pérdida total"])
        self.assertEqual(direct_reference("Pregunta desconocida", "P1", self.policies, fragments), [])

    def test_ac009_retriever_only_receives_question_k_policy_and_hit_is_not_sufficiency(self):
        calls = []
        def retrieve(*args):
            calls.append(args)
            return [{"tema": args[0], "extracto": "Pasaje", "fuente": "ley.txt#art-1", "fragment_id": "f1"}]
        questions = [{"id": 1, "pregunta": "Pregunta legal", "tipo": "legal", "fuente": "ley.txt",
                      "respuesta_esperada": "No se entrega al buscador"},
                     {"id": 2, "pregunta": "¿Terceros Básico cubre lunas?", "tipo": "poliza", "fuente": "poliza.md"}]
        judgements = {1: {"suficiente": False, "motivo": "Fuente correcta, falta respuesta"},
                      2: {"suficiente": True, "motivo": "Pero fuente incorrecta"}}
        rows = evaluate(questions, self.policies, retrieve, judgements)
        self.assertEqual(calls, [("Pregunta legal", 4, ""), (questions[1]["pregunta"], 4, "P1")])
        self.assertEqual([r["hit_at_4"] for r in rows], [True, False])
        self.assertEqual([r["correcta"] for r in rows], [False, False])
        self.assertEqual(rows[0]["fragment_ids"], ["f1"])
        self.assertEqual(rows[0]["motivo"], judgements[1]["motivo"])

    def test_ac009_missing_or_non_boolean_judgement_cannot_count_as_success(self):
        q = [{"id": 1, "pregunta": "Legal", "tipo": "legal", "fuente": "ley.txt"}]
        for judgement in [{}, {1: {"suficiente": "false", "motivo": "Texto"}},
                          {1: {"suficiente": True, "motivo": ""}}]:
            with self.subTest(judgement=judgement), self.assertRaises(ValueError):
                evaluate(q, self.policies, lambda *args: [], judgement)

    def test_ac009_expected_source_only_at_fifth_position_is_not_hit_at_four(self):
        q = [{"id": 1, "pregunta": "Legal", "tipo": "legal", "fuente": "correcta.txt"}]
        results = [{"fuente": "otra.txt"}] * 4 + [{"fuente": "correcta.txt"}]
        row = evaluate(q, self.policies, lambda *args: results,
                       {1: {"suficiente": True, "motivo": "Juicio conservado"}})[0]
        self.assertFalse(row["hit_at_4"])
        self.assertFalse(row["correcta"])
        self.assertEqual(len(row["fuentes"]), 4)


if __name__ == "__main__":
    unittest.main()
