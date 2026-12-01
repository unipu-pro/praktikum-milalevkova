import llm


def test_read_version(monkeypatch, tmp_path):
    version_file = tmp_path / "version.txt"
    version_file.write_text("1.2.3", encoding="utf-8")
    monkeypatch.setattr(llm, "VERSION_FILE", version_file)

    assert llm.read_version() == "1.2.3"


def test_read_version_when_file_is_missing(monkeypatch, tmp_path):
    missing_file = tmp_path / "version.txt"
    monkeypatch.setattr(llm, "VERSION_FILE", missing_file)

    assert llm.read_version() == "0.0.0"