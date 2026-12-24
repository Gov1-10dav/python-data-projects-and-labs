import unittest
from soul import closet_to_zero

# py -3 -m unittest practic_unit_second  -v

class TestClosetToZero(unittest.TestCase):

    def test_mixed_numbers(self):
        self.assertEqual(closet_to_zero([-10, -5, 0, 5, 10]), 0)
        self.assertEqual(closet_to_zero([-3, -2, 1, 2, 3]), 1)

    def test_contains_zero(self):
        self.assertEqual(closet_to_zero([0, 1, 2, 3]), 0)
        self.assertEqual(closet_to_zero([-1, -2, -3, 0]), 0)

    def test_equal_distance_negative_first(self):
        self.assertEqual(closet_to_zero([-1, 1]), -1)
        self.assertEqual(closet_to_zero([-2, 2]), -2)

    def test_equal_distance_positive_first(self):
        self.assertEqual(closet_to_zero([1, -1]), 1)
        self.assertEqual(closet_to_zero([2, -2]), 2)

    def test_single_element(self):
        self.assertEqual(closet_to_zero([5]), 5)
        self.assertEqual(closet_to_zero([-5]), -5)

    def test_large_numbers(self):
        self.assertEqual(closet_to_zero([-1000000, 1000000]), -1000000)
        self.assertEqual(closet_to_zero([999999, -999999]), 999999)

    def test_extreme_floats(self):
        self.assertEqual(closet_to_zero([-1e10, 1e10]), -1e10)
        self.assertEqual(closet_to_zero([1e10, -1e10]), 1e10)

    def test_large_dataset_performance(self):
        large_list = list(range(-1000000, 1000001))
        self.assertEqual(closet_to_zero(large_list), 0)

    def test_empty_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            closet_to_zero([])

    def test_invalid_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            closet_to_zero("not a list")
        with self.assertRaises(TypeError):
            closet_to_zero(123)
        with self.assertRaises(TypeError):
            closet_to_zero(None)

    if __name__ == "__main__":
        unittest.main()