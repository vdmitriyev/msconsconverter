import csv
import json
import logging
from pathlib import Path

import pytest

from msconsconverter.constants import CSV_DELIMITER
from msconsconverter.functions import convert_csv_to_json, convert_single


def test_json_from_converter_output(tmp_path):
    sample = Path(__file__).parent / "data" / "MSCONS_TL_SAMPLE01.txt"
    convert_single(str(sample), str(tmp_path), logging.getLogger(__name__))

    with next(tmp_path.glob("*.csv")).open(newline="") as csv_file:
        rows = list(csv.DictReader(csv_file, delimiter=CSV_DELIMITER))

    assert len(rows) > 1
    assert json.loads(convert_csv_to_json(rows)) == rows


@pytest.mark.parametrize("data", [[], {}])
def test_empty_data(data):
    assert json.loads(convert_csv_to_json(data)) == data


def test_nested_and_sparse_records():
    data = {"rows": [{"id": 1, "value": 0.25, "active": True}, {"id": 2, "value": None}]}
    assert json.loads(convert_csv_to_json(data)) == data


def test_rejects_non_finite_numbers():
    with pytest.raises(ValueError):
        convert_csv_to_json({"value": float("nan")})


def test_special_characters_and_unicode():
    rows = [{"name": 'Zähler, "Küche"\n東京'}]
    result = convert_csv_to_json(rows)
    assert "東京" in result
    assert json.loads(result) == rows

    escaped = convert_csv_to_json(rows, ensure_ascii=True)
    assert escaped.isascii()
    assert json.loads(escaped) == rows


def test_formatting():
    row = {"id": 1, "value": "0"}
    assert convert_csv_to_json(row) == '{\n    "id": 1,\n    "value": "0"\n}'
    assert convert_csv_to_json(row, indent=None) == '{"id":1,"value":"0"}'
