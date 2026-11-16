"""Test dei tool registrati dall'agente della chat (nessuna chiamata a OpenAI)."""
from agents import FunctionTool

from chat import crea_agente


def schema_cerca_documenti(gara: str | None) -> dict:
    agente, _ = crea_agente(gara)
    (tool,) = [t for t in agente.tools if isinstance(t, FunctionTool) and t.name == "cerca_documenti"]
    return tool.params_json_schema


def test_con_gara_il_parametro_gara_non_c_e() -> None:
    schema = schema_cerca_documenti("pulizie-villoresi")
    assert set(schema["properties"]) == {"domanda"}


def test_senza_gara_il_parametro_gara_c_e_ed_e_opzionale() -> None:
    schema = schema_cerca_documenti(None)
    assert set(schema["properties"]) == {"domanda", "gara"}
    # Nello schema strict dell'SDK un parametro opzionale è "nullable": il modello lo lascia a null.
    assert {"type": "null"} in schema["properties"]["gara"]["anyOf"]


def test_gare_simili_solo_con_gara() -> None:
    con_gara, _ = crea_agente("pulizie-villoresi")
    senza_gara, _ = crea_agente(None)
    assert "gare_simili" in [t.name for t in con_gara.tools]
    assert "gare_simili" not in [t.name for t in senza_gara.tools]
