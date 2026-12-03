"""Unit tests for scripts/po_tools.py (no network)."""
import json
import os
import shutil

import pytest

import po_tools as po
from conftest import FIXTURES, fixture


# ------------------------------------------------------------------ ratio / cutoff
def test_ratio_identical_and_case_punctuation_insensitive():
    assert po.ratio("Attention Is All You Need", "attention is all you need.") == 100


def test_ratio_near_miss_is_below_verified_threshold():
    r = po.ratio("Attention Is All You Need", "Is Attention All You Need?")
    assert po.CANDIDATE_AT < r < po.VERIFIED_AT


def test_ratio_unrelated_is_low():
    assert po.ratio("Attention Is All You Need", "Deep Residual Learning for Image Recognition") < 50


@pytest.mark.parametrize("year,month,cutoff,expected", [
    (2023, 5, "2024-01", True),
    (2024, 1, "2024-01", False),   # same month as cutoff counts as after it
    (2024, None, "2024-02", True),  # unknown month treated as January
    (2025, 3, "2024-12", False),
    (None, None, "2024-01", True),  # unknown year cannot be excluded
    (2030, 1, None, True),          # no cutoff
])
def test_before_cutoff(year, month, cutoff, expected):
    assert po.before_cutoff(year, month, cutoff) is expected


# ------------------------------------------------------------------ lookup parsing
def test_crossref_near_miss_never_verified():
    hit = po.parse_crossref(fixture("lookup", "crossref_attention.json"), "Attention Is All You Need", 2017, None)
    assert hit is None or hit["match"] < po.VERIFIED_AT


def test_crossref_exact_title_verified():
    hit = po.parse_crossref(fixture("lookup", "crossref_attention.json"), "Is Attention All You Need?", None, None)
    assert hit["match"] == 100 and hit["source"] == "crossref"


def test_crossref_cutoff_excludes_later_items():
    hit = po.parse_crossref(fixture("lookup", "crossref_attention.json"), "Is Attention All You Need?", None, "2025-01")
    assert hit is None or hit["title"] != "Is Attention All You Need?"


def test_arxiv_parse_and_cutoff():
    xml = fixture("lookup", "arxiv_attention_constructed.xml")
    hit = po.parse_arxiv(xml, "Attention Is All You Need", 2017, "2026-01")
    assert hit["match"] == 100 and hit["arxiv_id"] == "1706.03762" and hit["year"] == 2017
    assert hit["authors"] == ["Ashish Vaswani", "Noam Shazeer"]
    assert po.parse_arxiv(xml, "Attention Is All You Need", 2017, "2017-06") is None


def test_lookup_statuses_and_exit_codes():
    def verified(title, year, cutoff):
        return {"source": "x", "_rank": 100, "match": 100, "title": title}

    def weak(title, year, cutoff):
        return {"source": "x", "_rank": 80, "match": 80, "title": title}

    def boom(title, year, cutoff):
        raise ConnectionRefusedError("refused")

    res = po.lookup("T", sources=(("crossref", verified), ("arxiv", boom)))
    assert res["crossref"]["status"] == "verified" and "_rank" not in res["crossref"]
    assert res["errors"] and po.lookup_exit_code(res) == 0
    res = po.lookup("T", sources=(("crossref", weak), ("arxiv", lambda *a: None)))
    assert res["crossref"]["status"].startswith("check") and po.lookup_exit_code(res) == 1
    res = po.lookup("T", sources=(("crossref", boom), ("arxiv", boom)))
    assert po.lookup_exit_code(res) == 2


# ------------------------------------------------------------------ keys and bib
def test_make_key_skips_stopwords_and_dedupes():
    used = set()
    p = {"authors": ["Ashish Vaswani"], "year": 2017, "title": "Attention Is All You Need"}
    assert po.make_key(p, used) == "Vaswani2017AttentionAll"
    assert po.make_key(p, used) == "Vaswani2017AttentionAlla"
    assert po.make_key(p, used) == "Vaswani2017AttentionAllb"


def test_make_key_without_authors():
    assert po.make_key({"title": "The Data", "year": 2020, "authors": [""]}, set()) == "Anon2020Data"


def test_bib_entries_kinds_and_escaping():
    papers = [
        {"title": "A Preprint & More", "authors": ["Ann Lee"], "year": 2024, "venue": "arXiv", "arxiv_id": "2401.00001"},
        {"title": "A Conference Paper", "authors": ["Bo Chen"], "year": 2023, "venue": "ACL", "doi": "10.1/x"},
        {"title": "A Journal Paper", "authors": ["Cy Dee"], "year": 2022, "journal": "TACL", "volume": "10"},
        {"title": "Keyed", "authors": ["Di Eve"], "year": 2021, "venue": "EMNLP", "citation_key": "custom2021"},
    ]
    entries, cmap = po.bib_entries(papers)
    text = "\n".join(entries)
    assert "@article{Lee2024PreprintMore," in text
    assert "journal = {arXiv preprint arXiv:2401.00001}" in text and "eprint = {2401.00001}" in text
    assert "title = {{A Preprint \\& More}}" in text
    assert "@inproceedings{Chen2023ConferencePaper," in text and "booktitle = {ACL}" in text and "doi = {10.1/x}" in text
    assert "@article{Dee2022JournalPaper," in text and "journal = {TACL}" in text and "volume = {10}" in text
    assert "@inproceedings{custom2021," in text
    assert set(cmap) == {"Lee2024PreprintMore", "Chen2023ConferencePaper", "Dee2022JournalPaper", "custom2021"}
    assert papers[0]["citation_key"] == "Lee2024PreprintMore"


def test_bib_writes_files_and_updates_registry(tmp_path):
    reg = tmp_path / "registry.json"
    reg.write_text(json.dumps([{"title": "Ünïcode Títle", "authors": ["Zoë Ä"], "year": 2020, "venue": "LREC",
                                "abstract": "x"}]), encoding="utf-8")
    out = tmp_path / "paper"
    assert po.main(["bib", str(reg), str(out)]) == 0
    bibtext = (out / "references.bib").read_text(encoding="utf-8")
    assert "Ünïcode Títle" in bibtext
    cmap = json.loads((out / "citation_map.json").read_text(encoding="utf-8"))
    key = next(iter(cmap))
    assert json.loads(reg.read_text(encoding="utf-8"))[0]["citation_key"] == key
    # idempotent: a second run keeps the same key
    assert po.main(["bib", str(reg), str(out)]) == 0
    assert next(iter(json.loads((out / "citation_map.json").read_text(encoding="utf-8")))) == key


# ------------------------------------------------------------------ gates
def test_gates_clean_paper():
    res = po.gate_text(fixture("tex", "good.tex"), fixture("tex", "references.bib"), fixture("tex", "log.md"))
    assert res["decimals_not_found_in_log"] == []          # 87.4, 85.1, 2.3 are in the log
    assert res["cite_keys_missing_from_bib"] == []
    assert res["anonymity_flags"] == []
    assert res["bib_entries_never_cited"] == 1              # Unused2019Entry
    assert po.gates_exit_code(res) == 0


def test_gates_ignore_lengths_and_comments():
    tex = "\\begin{document}\\includegraphics[width=0.48\\linewidth]{a}\\vspace{2.5pt} 3.5cm % 99.9\n\\end{document}"
    res = po.gate_text(tex, "", "nothing here")
    assert res["decimals_not_found_in_log"] == []


def test_gates_flag_bad_paper():
    res = po.gate_text(fixture("tex", "bad.tex"), fixture("tex", "references.bib"), fixture("tex", "log.md"))
    assert res["decimals_not_found_in_log"] == ["91.3"]
    assert res["cite_keys_missing_from_bib"] == ["Missing2020Key"]
    flags = " ".join(res["anonymity_flags"]).lower()
    assert "jane.doe@uni.example.edu" in flags and "github.com/janedoe" in flags and "our previous work" in flags
    assert po.gates_exit_code(res) == 1


def test_gates_two_optional_args_cite_is_seen():
    res = po.gate_text("\\begin{document}\\citep[see][p.~3]{A,B}\\textcite{C}\\end{document}", "@x{A,\n}", "")
    assert res["cite_keys_missing_from_bib"] == ["B", "C"]


@pytest.mark.parametrize("ref_page,limit,prefix", [(8, 8, "ok"), (5, 8, "ok"), (9, 8, "check"), (11, 8, "over")])
def test_page_limit_status(ref_page, limit, prefix):
    assert po.page_limit_status(ref_page, limit).startswith(prefix)


def test_references_start_page_and_gate_pages():
    pages = ["Intro text", "More text\n7 References\n[1] A.", "Appendix", ""]
    assert po.references_start_page(pages) == 2
    res = po.gate_text("\\begin{document}\\end{document}", "", "", pages, page_limit=1)
    assert res["pages_total"] == 3 and res["references_start_page"] == 2
    assert res["page_limit_status"].startswith("check")
    assert po.gates_exit_code(res) == 1


# ------------------------------------------------------------------ CLI
def test_cli_version_and_help(capsys):
    assert po.main(["version"]) == 0
    assert "po_tools 0.1.0" in capsys.readouterr().out
    assert po.main([]) == 0
    assert "lookup" in capsys.readouterr().out
    with pytest.raises(SystemExit) as ex:
        po.main(["--help"])
    assert ex.value.code == 0


def test_cli_gates_exit_codes(tmp_path, capsys):
    for name in ("good.tex", "bad.tex", "references.bib", "log.md"):
        shutil.copy(os.path.join(FIXTURES, "tex", name), tmp_path / name)
    log = str(tmp_path / "log.md")
    assert po.main(["gates", str(tmp_path), "good.tex", log, "--page-limit", "8"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert "no compiled PDF: page-limit check skipped" in out["notes"]
    assert po.main(["gates", str(tmp_path), "bad.tex", log]) == 1


def test_cli_errors_exit_2(tmp_path, capsys):
    assert po.main(["bib", str(tmp_path / "missing.json"), str(tmp_path)]) == 2
    assert po.main(["gates", str(tmp_path), "missing.tex", str(tmp_path / "log.md")]) == 2
    assert po.main(["lookup", "x", "--cutoff", "2024"]) == 2
    with pytest.raises(SystemExit) as ex:
        po.main(["nonsense"])
    assert ex.value.code == 2


def test_cli_compile_without_latexmk(tmp_path, monkeypatch):
    monkeypatch.setattr(po.shutil, "which", lambda name: None)
    assert po.main(["compile", str(tmp_path), "main.tex"]) == 2


def test_match_cli(capsys):
    assert po.main(["match", "A B C", "a b c"]) == 0
    assert capsys.readouterr().out.strip() == "100"


def test_bib_custom_file_name(tmp_path):
    reg = tmp_path / "registry.json"
    reg.write_text(json.dumps([{"title": "T", "authors": ["A B"], "year": 2020, "venue": "ACL"}]), encoding="utf-8")
    assert po.main(["bib", str(reg), str(tmp_path), "--bib", "refs.bib"]) == 0
    assert (tmp_path / "refs.bib").exists() and not (tmp_path / "references.bib").exists()


def test_crossref_doi_record_and_lookup_with_doi(monkeypatch):
    def offline(url, timeout=15):
        raise ConnectionRefusedError("offline test")
    monkeypatch.setattr(po, "_get", offline)
    item = json.loads(fixture("lookup", "crossref_attention.json"))["message"]["items"][0]
    payload = json.dumps({"status": "ok", "message": item})
    hit = po.parse_crossref_doi(payload, item["title"][0], None, None)
    assert hit["match"] == 100 and hit["source"] == "crossref"
    res = po.lookup("Some Title", doi="10.1/x",
                    sources=(("crossref", lambda *a: None), ("arxiv", lambda *a: None)))
    assert res["crossref_doi"] is None and res["errors"][0].startswith("crossref_doi:")  # recorded, not raised
    assert po.lookup_exit_code({"crossref_doi": {"status": "verified"}, "crossref": None, "arxiv": None,
                                "errors": []}) == 0


@pytest.mark.parametrize("query,found,expected", [
    ("Attention Is All You Need", "Attention is all you need.", "verified"),
    ("Unsupervised Cross-lingual Representation Learning at Scale",
     "Unsupervised Cross-Lingual Representation Learning", "check"),      # the real trap seen in the dry run
    ("BERT", "BERT: Pre-training of Deep Bidirectional Transformers", "check"),
    ("Attention Is All You Need", "Is Attention All You Need?", "check"),
])
def test_title_status(query, found, expected):
    assert po.title_status(query, found, po.ratio(query, found)).startswith(expected)


def test_lookup_flags_conflicting_sources():
    def cr(t, y, c):
        return {"source": "crossref", "match": 92, "title": "Unsupervised Cross-Lingual Representation Learning"}

    def ax(t, y, c):
        return {"source": "arxiv", "match": 100, "title": "Unsupervised Cross-lingual Representation Learning at Scale"}

    res = po.lookup("Unsupervised Cross-lingual Representation Learning at Scale", sources=(("crossref", cr), ("arxiv", ax)))
    assert res["crossref"]["status"].startswith("check") and res["arxiv"]["status"] == "verified"
    assert "conflict" in res


def test_make_key_folds_accents():
    assert po.make_key({"authors": ["Josip Jukić"], "year": 2023, "title": "Écoles et Modèles"}, set()) == \
        "Jukic2023EcolesEt"
