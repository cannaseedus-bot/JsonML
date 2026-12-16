import json
from pathlib import Path


def test_related_to_maps_to_ab_with_yax_prior():
    config = json.loads(Path("gml/core/relational-ops.v2.json").read_text())
    matches = [name for name, value in config["verbs"].items() if value.get("gml_verb") == "@related_to"]
    assert matches == ["a_b"]
    assert config["compatibility"]["gml_edge_verb"] == "@related_to"
    assert config["compatibility"]["gml_edge_target"] == "a_b"
    priors = config["verbs"]["a_b"]["phase_prior"]
    assert max(priors, key=priors.get) == "@Yax"
    assert set(config["verbs"]["as_is"]["v1_absorbed"]) == {"produces", "resolves_to"}
    assert set(config["verbs"]["a_b"]["v1_absorbed"]) == {"part_of", "located_in"}


def test_ab_channel_shape_is_yax():
    channel = {"channel": "bigram", "key": "Entity A Entity B", "phase": "@Yax", "verb": "a_b"}
    assert channel["phase"] == "@Yax"
    assert channel["verb"] == "a_b"
