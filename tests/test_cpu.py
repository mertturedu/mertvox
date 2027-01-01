import unittest

import torch

from mertvox.cpu import ProcessorMath, computer_memory, plan


class PlanTest(unittest.TestCase):
    """What runs where, from the free memory of the graphics card and the memory of the computer (GB)."""

    def test_card_with_enough_memory_runs_everything(self):
        self.assertEqual(plan("cuda", 5.7, 32, True), ("cuda", False, ""))

    def test_4_gb_card_shares_the_work_with_the_processor(self):
        found = plan("cuda", 3.9, 16, True)
        self.assertEqual(found[:2], ("cuda", True))
        self.assertIn("3.9 GB free", found.warning)

    def test_very_small_card_is_not_used(self):
        found = plan("cuda:0", 1.9, 16, True)
        self.assertEqual(found.device, "cpu")
        self.assertIn("1.9 GB free", found.warning)

    def test_too_little_memory_is_said_clearly(self):
        self.assertIn("NOT ENOUGH MEMORY", plan("cpu", None, 8, True).warning)
        self.assertNotIn("NOT ENOUGH MEMORY", plan("cpu", None, 16, True).warning)
        self.assertNotIn("NOT ENOUGH MEMORY", plan("cpu", None, None, False).warning)

    def test_apple_gpu_is_left_alone(self):
        self.assertEqual(plan("mps", None, 8, False), ("mps", False, ""))

    def test_memory_of_this_computer(self):
        self.assertTrue(1 < computer_memory() < 1e5)


class MathTest(unittest.TestCase):
    def test_result_is_that_of_float32(self):
        """16 bit storage may only round (about 0.03%); where it does not work nothing changes."""
        math, x, weight, bias = ProcessorMath(), torch.randn(3, 64), torch.randn(32, 64) * 0.02, torch.randn(32) * 0.02
        for offset in (None, bias):
            right = torch.nn.functional.linear(x, weight, offset)
            error = (math.linear(x, math.pack(weight, offset)) - right).norm() / right.norm()
            self.assertLess(float(error), 1e-3)


if __name__ == "__main__":
    unittest.main()
