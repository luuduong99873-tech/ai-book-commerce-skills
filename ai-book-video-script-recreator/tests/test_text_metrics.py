from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT_PATH = Path(__file__).parents[1] / "scripts" / "text_metrics.py"
SPEC = importlib.util.spec_from_file_location("text_metrics", SCRIPT_PATH)
assert SPEC and SPEC.loader
text_metrics = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(text_metrics)


class TextMetricsTests(unittest.TestCase):
    def test_normalize_and_effective_text(self) -> None:
        self.assertEqual(text_metrics.normalize("ＡＩ　视频\r\n带货"), "AI 视频\n带货")
        self.assertEqual(text_metrics.effective_text("AI，视频！"), "ai视频")

    def test_repeated_sentence_detection(self) -> None:
        source = "退休以后，真正难的不是没工作。手机突然安静了。"
        draft = "先说一句。退休以后，真正难的不是没工作！新的结尾。"
        self.assertEqual(
            text_metrics.repeated_sentences(source, draft),
            ["退休以后,真正难的不是没工作!"],
        )

    def test_number_differences(self) -> None:
        result = text_metrics.analyze("他被贬23年，写了2首诗。", "他被贬27年，写了2首诗。")
        number_info = result["number_tokens"]
        self.assertIn("23年", number_info["missing_from_draft"])
        self.assertIn("27年", number_info["new_in_draft"])

    def test_chinese_number_words_do_not_create_false_positives(self) -> None:
        text = "一致性很重要，一生只做一件事，百分比不是数字。"
        self.assertEqual(text_metrics.number_tokens(text), [])

    def test_comma_and_chinese_number_with_units(self) -> None:
        text = "1931年收入1,000元，卖出三百本。"
        self.assertEqual(
            text_metrics.number_tokens(text),
            ["1931年", "1,000元", "三百本"],
        )

    def test_approved_span_is_removed(self) -> None:
        source = "点击左下角看看这本书。前面是内容。"
        draft = "点击左下角看看这本书。后面是新内容。"
        baseline = text_metrics.analyze(source, draft)
        result = text_metrics.analyze(
            source, draft, approved=["点击左下角看看这本书。"]
        )
        self.assertEqual(result["literal_overlap"]["repeated_full_sentences"], [])
        self.assertEqual(
            result["effective_characters"], baseline["effective_characters"]
        )
        self.assertEqual(
            result["estimated_ai_voice_minutes"],
            baseline["estimated_ai_voice_minutes"],
        )

    def test_empty_input(self) -> None:
        result = text_metrics.analyze("", "")
        self.assertIsNone(result["effective_characters"]["draft_change_ratio"])
        self.assertEqual(result["literal_overlap"]["longest_common_effective_span_length"], 0)

    def test_jaccard_bounds(self) -> None:
        self.assertEqual(text_metrics.jaccard_ngrams("完全一样", "完全一样"), 1.0)
        self.assertGreaterEqual(text_metrics.jaccard_ngrams("甲乙丙丁", "甲乙新的"), 0.0)
        self.assertLessEqual(text_metrics.jaccard_ngrams("甲乙丙丁", "甲乙新的"), 1.0)

    def test_voice_and_rhythm_hints(self) -> None:
        draft = (
            "值得一提的是，很多人陷入了严重的情感内耗。\n\n"
            "这是一句非常非常长而且中间完全没有标点停顿的测试句子用来验证超长气口检测功能是否正常工作。\n\n"
            + "每段只讲一个画面，才方便按段分镜。这里用很多短句，把一段拉长到一百字以上。" * 4
        )
        result = text_metrics.analyze("原稿短句。", draft)
        hints = result["voice_and_rhythm_hints"]
        self.assertIn("值得一提的是", hints["ai_cliche_hits"])
        self.assertIn("情感内耗", hints["ai_cliche_hits"])
        self.assertEqual(len(hints["long_breath_clauses"]), 1)
        self.assertEqual(len(hints["long_paragraphs"]), 1)
        self.assertEqual(hints["long_paragraphs"][0]["paragraph_index"], 3)

    def test_resolve_authorized_path_rejects_escape(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "authorized"
            outside = Path(tmp) / "outside.txt"
            root.mkdir()
            inside = root / "ok.txt"
            inside.write_text("测试稿件", encoding="utf-8")
            outside.write_text("越界内容", encoding="utf-8")

            self.assertEqual(
                text_metrics.read_text("ok.txt", allowed_root=root),
                "测试稿件",
            )
            with self.assertRaises(ValueError):
                text_metrics.read_text("../outside.txt", allowed_root=root)
            with self.assertRaises(ValueError):
                text_metrics.read_text(str(outside), allowed_root=root)


if __name__ == "__main__":
    unittest.main()
