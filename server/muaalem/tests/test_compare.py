"""اختبارات المقارنة دون النموذج: نغيّر الرسم الصوتي الصحيح كما لو نُطق خطأ.
التشغيل: python -m pytest server/muaalem/tests  (أو python server/muaalem/tests/test_compare.py)"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app import compare, reference, PH  # noqa: E402


def run(keys, mutate=lambda x: x):
    words, ref, bounds, alts = reference(keys)
    return compare(words, ref, bounds, alts, mutate(ref)), ref


def errs(res):
    return [(x["a"], x["i"], [e["kind"] for e in x["errors"]]) for x in res if x.get("errors")]


def test_correct():
    (res, tail), _ = run([(1, 2)])
    assert errs(res) == [] and len(res) == 4 and tail == ""


def test_kasra_instead_of_damma():  # «الحمدِ» بدل «الحمدُ»
    (res, _), ref = run([(1, 2)], lambda r: r.replace("حَمدُ", "حَمدِ", 1))
    assert errs(res) == [(2, 0, ["haraka"])], errs(res)
    assert "كسرة مكان ضمة" in res[0]["errors"][0]["msg"]


def test_partial_is_not_error():
    words, ref, bounds, alts = reference([(1, 2)])
    res, _ = compare(words, ref, bounds, alts, ref[:bounds[1][1]])
    assert errs(res) == [] and len(res) == 2


def test_wrong_last_word():
    (res, _), ref = run([(1, 2)], lambda r: r[:-4] + "قِين")
    assert errs(res) and errs(res)[-1][1] == 3, errs(res)


def test_skipped_word():
    words, ref, bounds, alts = reference([(1, 2)])
    out = ref[:bounds[1][0]] + ref[bounds[2][0]:]
    res, _ = compare(words, ref, bounds, alts, out)
    assert (2, 1, ["word"]) in errs(res), errs(res)


def test_madd_length_allowed():
    (res, _), _ = run([(1, 4)], lambda r: r.replace(PH.yaa_madd * 4, PH.yaa_madd * 6))
    assert errs(res) == []


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f(); print("✓", n)
