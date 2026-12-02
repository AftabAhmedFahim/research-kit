"""Tests for the review-mode (anonymous build) preamble checks in po_tools.gates."""
import pytest

import po_tools as po
from conftest import fixture


@pytest.mark.parametrize("preamble,flagged", [
    (r"\documentclass{article}\usepackage[review]{cvpr}", False),
    (r"\documentclass{article}\usepackage{cvpr}", True),
    (r"\documentclass{article}\usepackage[pagenumbers]{cvpr}", True),
    (r"\documentclass{article}\usepackage[review]{acl}", False),
    (r"\documentclass{article}\usepackage{acl}", True),
    ("\\documentclass{article}\\usepackage{iclr2025_conference}\n\\iclrfinalcopy", True),
    ("\\documentclass{article}\\usepackage{iclr2025_conference}\n% \\iclrfinalcopy", False),
    (r"\documentclass{article}\usepackage[final]{neurips_2025}", True),
    (r"\documentclass{article}\usepackage{neurips_2025}", False),
    (r"\documentclass{article}\usepackage[accepted]{icml2025}", True),
    (r"\documentclass{article}\usepackage[submission]{aaai25}", False),
    (r"\documentclass{article}\usepackage{aaai25}", True),
    (r"\documentclass[sigconf,review,anonymous]{acmart}", False),
    (r"\documentclass[sigconf]{acmart}", True),
    (r"\documentclass[conference]{IEEEtran}", False),
])
def test_review_mode_flags(preamble, flagged):
    tex = preamble + "\n" + r"\begin{document}\usepackage{cvpr}\end{document}"  # body is ignored
    assert bool(po.review_mode_flags(tex)) is flagged


def test_camera_ready_skips_anonymity_checks():
    tex = fixture("tex", "bad.tex").replace(r"\documentclass{article}", r"\documentclass{article}\usepackage{acl}")
    res = po.gate_text(tex, "", fixture("tex", "log.md"), camera_ready=True)
    assert res["anonymity_flags"] == [] and res["review_mode_flags"] == []
    res = po.gate_text(tex, "", fixture("tex", "log.md"))
    assert res["review_mode_flags"] == ["ACL style loaded without [review]"]
    assert po.gates_exit_code(res) == 1
