"""Unit tests for scripts/search.py (no network: every HTTP call is faked)."""
import json
import re
import urllib.error
import urllib.parse

import pytest

import search as s
from conftest import fixture


# ------------------------------------------------------------------ parsers
def test_parse_openalex_recorded():
    recs = s.parse_openalex(fixture("search", "openalex_bengali_sentiment.json"))
    assert len(recs) == 3
    r = recs[0]
    assert r["title"] == "A Stacked Ensemble Approach to Bengali Sentiment Analysis"
    assert r["year"] == 2020 and r["authors"] == ["Kamal Sarkar"]
    assert r["ids"]["doi"] == "10.1007/978-3-030-44689-5_10" and r["ids"]["openalex"].startswith("W")
    assert r["url"] == "https://doi.org/10.1007/978-3-030-44689-5_10" and r["source"] == "openalex"
    assert recs[2]["ids"]["arxiv"] == "2401.10535"          # found via an arxiv.org location
    assert set(recs[0]) >= {"title", "year", "authors", "venue", "ids", "url"}


def test_openalex_abstract_reconstruction():
    assert s.openalex_abstract({"world": [1], "hello": [0], "again": [2]}) == "hello world again"
    assert s.openalex_abstract(None) is None


def test_parse_arxiv_constructed():
    recs = s.parse_arxiv(fixture("search", "arxiv_constructed.xml"))
    assert [r["ids"]["arxiv"] for r in recs] == ["1706.03762", "1810.04805", "cs/0112017"]
    assert recs[0]["title"] == "Attention Is All You Need"        # whitespace collapsed
    assert recs[0]["abstract"] == "Fixture abstract text for the Transformer paper."
    assert recs[0]["venue"] == "arXiv" and recs[0]["year"] == 2017
    assert recs[1]["venue"] == "NAACL-HLT 2019" and recs[1]["ids"]["doi"] == "10.18653/v1/n19-1423"
    assert recs[0]["url"] == "https://arxiv.org/abs/1706.03762"


def test_parse_s2_constructed():
    recs = s.parse_s2(fixture("search", "s2_constructed.json"))
    assert recs[0]["ids"]["s2"] == "204e3073870fae3d05bcbc2f6a8e263d9b72e776"
    assert recs[0]["ids"]["arxiv"] == "1706.03762" and recs[0]["ids"]["doi"] is None
    assert recs[1]["ids"]["doi"] == "10.18653/v1/n19-1423"
    assert "abstract" not in recs[1]                                # null abstract omitted


def test_parse_dblp_constructed():
    recs = s.parse_dblp(fixture("search", "dblp_constructed.json"))
    assert recs[0]["title"] == "Attention is All you Need"          # trailing period removed
    assert recs[0]["authors"] == ["Ashish Vaswani", "Wei Li"]        # homonym number removed
    assert recs[1]["authors"] == ["Jacob Devlin"]                    # single author given as a dict
    assert recs[1]["ids"]["arxiv"] == "1810.04805" and recs[1]["venue"] == "CoRR"
    assert recs[1]["ids"]["doi"] == "10.48550/arxiv.1810.04805"


@pytest.mark.parametrize("text,expected", [
    ("http://arxiv.org/abs/2401.10535v2", "2401.10535"),
    ("https://arxiv.org/pdf/2401.10535.pdf", "2401.10535"),
    ("10.48550/arXiv.1810.04805", "1810.04805"),
    ("https://doi.org/10.1145/1", None),
    ("", None),
])
def test_arxiv_id_from(text, expected):
    assert s.arxiv_id_from(text) == expected


# ------------------------------------------------------------------ request building
def test_build_requests():
    url, h = s.build_request("arxiv", "bengali sentiment", 5, 2019, 2024)
    q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
    assert q["search_query"] == ["all:bengali AND all:sentiment AND submittedDate:[201901010000 TO 202412312359]"]
    assert q["max_results"] == ["5"] and "research-kit" in h["User-Agent"]

    url, _ = s.build_request("arxiv", "Low-rank adaptation of large language models", 5)
    q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
    assert q["search_query"] == ["all:Low-rank AND all:adaptation AND all:large AND all:language AND all:models"]

    url, h = s.build_request("openalex", "x", 3, 2020, None, {"OPENALEX_API_KEY": "k", "RESEARCH_KIT_MAILTO": "a@b.c"})
    q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
    assert q["filter"] == ["from_publication_date:2020-01-01"] and q["api_key"] == ["k"] and q["mailto"] == ["a@b.c"]

    url, h = s.build_request("s2", "x", 3, None, 2021, {"S2_API_KEY": "secret"})
    assert h["x-api-key"] == "secret" and "year=-2021" in url

    url, _ = s.build_request("dblp", "x", 10, 2020, 2021)
    assert "h=30" in url and "format=json" in url
    with pytest.raises(ValueError):
        s.build_request("scholar", "x", 1)


# ------------------------------------------------------------------ fetching / retries
class FakeGet:
    def __init__(self, *responses):
        self.responses = list(responses)
        self.calls = 0

    def __call__(self, url, headers):
        self.calls += 1
        r = self.responses.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


def test_fetch_retries_429_with_retry_after():
    waits = []
    get = FakeGet((429, {"Retry-After": "3"}, ""), (503, {}, ""), (200, {}, "ok"))
    assert s.fetch("s2", "https://api.semanticscholar.org/x", {}, get=get, sleep=waits.append) == "ok"
    assert waits == [3.0, 4.0] and get.calls == 3


def test_fetch_treats_arxiv_rate_exceeded_body_as_429():
    waits = []
    get = FakeGet((200, {}, "Rate exceeded."), (200, {}, "<feed/>"))
    assert s.fetch("arxiv", "https://export.arxiv.org/api/query", {}, get=get, sleep=waits.append) == "<feed/>"
    assert waits == [2.0]


def test_fetch_gives_up_on_persistent_429():
    get = FakeGet(*[(429, {}, "")] * 5)
    with pytest.raises(s.SearchError) as ex:
        s.fetch("s2", "https://api.semanticscholar.org/x", {}, get=get, sleep=lambda _: None)
    assert "S2_API_KEY" in ex.value.reason and not ex.value.blocked


@pytest.mark.parametrize("response,needle", [
    ((403, {}, "<html>403 Forbidden</html>"), "403"),
    ((202, {}, "<!doctype html><script id=\"anubis_challenge\">"), "bot-check"),
    (urllib.error.URLError(ConnectionRefusedError(111, "Connection refused")), "refused or unreachable"),
])
def test_fetch_blocked_sources_raise_one_line_reason(response, needle):
    with pytest.raises(s.SearchError) as ex:
        s.fetch("arxiv", "https://export.arxiv.org/api/query", {}, get=FakeGet(response), sleep=lambda _: None)
    assert needle in ex.value.reason and ex.value.blocked and "\n" not in ex.value.reason


# ------------------------------------------------------------------ CLI
def test_cli_json_lines_and_log(tmp_path, capsys):
    body = fixture("search", "openalex_bengali_sentiment.json")
    log = tmp_path / "lit" / "search_log.jsonl"
    rc = s.main(["openalex", "bengali sentiment", "--max", "2", "--json", "--log", str(log)],
                get=FakeGet((200, {}, body)), sleep=lambda _: None, env={})
    assert rc == 0
    lines = [json.loads(x) for x in capsys.readouterr().out.strip().splitlines()]
    assert len(lines) == 2 and lines[0]["source"] == "openalex"
    entry = json.loads(log.read_text(encoding="utf-8").strip())
    assert entry["n_results"] == 2 and entry["query"] == "bengali sentiment" and entry["results"][0]["ids"]["doi"]


def test_cli_year_filter_and_no_results(capsys):
    body = fixture("search", "openalex_bengali_sentiment.json")
    rc = s.main(["openalex", "x", "--from", "2030"], get=FakeGet((200, {}, body)), sleep=lambda _: None, env={})
    assert rc == 1 and "no results" in capsys.readouterr().err


def test_cli_blocked_source_prints_fallback_line(tmp_path, capsys):
    log = tmp_path / "log.jsonl"
    rc = s.main(["arxiv", "x", "--log", str(log)], get=FakeGet((403, {}, "")), sleep=lambda _: None, env={})
    err = capsys.readouterr().err.strip()
    assert rc == 2 and err.startswith("search.py: cannot reach arxiv") and "web search" in err
    assert "error" in json.loads(log.read_text(encoding="utf-8"))


def test_cli_text_output(capsys):
    body = fixture("search", "dblp_constructed.json")
    assert s.main(["dblp", "attention"], get=FakeGet((200, {}, body)), sleep=lambda _: None, env={}) == 0
    out = capsys.readouterr().out.splitlines()
    assert out[0].startswith("[2017] Attention is All you Need | Ashish Vaswani et al. | NIPS")


def test_cli_rejects_bad_arguments():
    for argv in (["arxiv", "x", "--max", "0"], ["arxiv", "x", "--from", "2024", "--to", "2020"], ["bing", "x"]):
        with pytest.raises(SystemExit) as ex:
            s.main(argv, get=FakeGet(), sleep=lambda _: None, env={})
        assert ex.value.code == 2


def test_parse_arxiv_live_recording():
    recs = s.parse_arxiv(fixture("search", "arxiv_lora_live.xml"))
    assert len(recs) == 2
    for r in recs:
        assert re.match(r"^\d{4}\.\d{4,5}$", r["ids"]["arxiv"]) and r["year"] and r["authors"] and r["abstract"]
        assert r["url"] == f"https://arxiv.org/abs/{r['ids']['arxiv']}"
