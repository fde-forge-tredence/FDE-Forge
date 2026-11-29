import json
import logging

import pytest

from c1_config import ConfigError, load_config


def test_good_config_loads_and_logs(tmp_path, caplog):
    cfg = tmp_path / "settings.json"
    cfg.write_text(json.dumps({"data_dir": "data", "min_rows": 100}))
    with caplog.at_level(logging.INFO):
        assert load_config(cfg) == {"data_dir": "data", "min_rows": 100}
    assert "settings.json" in caplog.text


def test_missing_file_names_the_path(tmp_path):
    with pytest.raises(ConfigError, match="nope.json"):
        load_config(tmp_path / "nope.json")


def test_broken_json_is_a_config_error(tmp_path):
    cfg = tmp_path / "settings.json"
    cfg.write_text('{"data_dir": "data",')
    with pytest.raises(ConfigError, match="not valid JSON"):
        load_config(cfg)


def test_missing_key_is_named(tmp_path):
    cfg = tmp_path / "settings.json"
    cfg.write_text(json.dumps({"data_dir": "data"}))
    with pytest.raises(ConfigError, match="min_rows"):
        load_config(cfg)
