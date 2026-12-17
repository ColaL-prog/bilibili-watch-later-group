"""Synthetic-only checks for the watch-later grouping workflow."""

from collections import Counter
import unittest


def in_saved_list(posted, saved):
    """Keep the creator's newest-first order and deduplicate IDs."""
    saved_set = set(saved)
    return list(dict.fromkeys(item for item in posted if item in saved_set))


def promote_one(saved, allowed_item):
    """Model a verified move of an existing item to the front."""
    if saved.count(allowed_item) != 1:
        raise ValueError("Target must be an unambiguous existing item")
    return [allowed_item] + [item for item in saved if item != allowed_item]


def verified_move(before, after, item):
    return (
        bool(after)
        and after[0] == item
        and Counter(before) == Counter(after)
        and [x for x in before if x != item] == [x for x in after if x != item]
    )


class GroupingTest(unittest.TestCase):
    def test_only_targets_already_in_list(self):
        self.assertEqual(in_saved_list(["new", "outside", "new", "old"], ["old", "new"]), ["new", "old"])

    def test_repeated_promotion_yields_oldest_first(self):
        saved = ["other-a", "new", "other-b", "old"]
        out = saved
        for target in in_saved_list(["new", "old"], saved):
            previous = out
            out = promote_one(out, target)
            self.assertTrue(verified_move(previous, out, target))
        self.assertEqual(out, ["old", "new", "other-a", "other-b"])

    def test_cannot_add_unknown_item(self):
        with self.assertRaises(ValueError):
            promote_one(["one"], "not-in-list")

    def test_duplicate_is_ambiguous(self):
        with self.assertRaises(ValueError):
            promote_one(["same", "same"], "same")

    def test_rejects_lost_members_or_reordered_bystanders(self):
        before = ["other-a", "target", "other-b"]
        self.assertFalse(verified_move(before, ["other-a", "other-b"], "target"))
        self.assertFalse(verified_move(before, ["target", "other-b", "other-a"], "target"))
        self.assertFalse(verified_move(before, before, "target"))


if __name__ == "__main__":
    unittest.main()
