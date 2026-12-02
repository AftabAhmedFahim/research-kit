"""Tests for po_tools.py keys (citation keys vs a .bib)."""
import json

import po_tools as po


def test_cited_keys_latex_and_pandoc():
    text = (r"See \citep[e.g.][p.~2]{Alpha2020X, Beta2021Y} and \textcite{Gamma2019Z}." "\n"
            r"% \cite{Commented2000Out}" "\n"
            "Markdown cites [@Delta2022W; @Eps2023V, p. 4] but not emails like a@b.com or @mentions.")
    assert po.cited_keys(text) == {"Alpha2020X", "Beta2021Y", "Gamma2019Z", "Delta2022W", "Eps2023V"}


def test_keys_cli(tmp_path, capsys):
    bib = tmp_path / "refs.bib"
    bib.write_text("@article{Alpha2020X,\n title={a}\n}\n\n@inproceedings{Unused2019,\n title={b}\n}\n", encoding="utf-8")
    ok = tmp_path / "ok.md"
    ok.write_text("Prior work [@Alpha2020X].", encoding="utf-8")
    bad = tmp_path / "bad.tex"
    bad.write_text(r"\cite{Alpha2020X,Ghost2024Q}", encoding="utf-8")
    assert po.main(["keys", str(ok), "--bib", str(bib)]) == 0
    capsys.readouterr()
    assert po.main(["keys", str(ok), str(bad), "--bib", str(bib)]) == 1
    out = json.loads(capsys.readouterr().out)
    assert list(out["missing_from_bib"]) == ["Ghost2024Q"] and out["bib_entries_never_cited"] == ["Unused2019"]
    assert po.main(["keys", str(tmp_path / "nope.md"), "--bib", str(bib)]) == 2
