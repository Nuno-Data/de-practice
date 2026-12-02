import numpy as np

from learn_data_eng import exercises_numpy as ex


def test_celsius_to_fahrenheit():
    result = ex.celsius_to_fahrenheit(np.array([0.0, 100.0, -40.0]))
    np.testing.assert_allclose(result, [32.0, 212.0, -40.0])


def test_count_above():
    assert ex.count_above(np.array([1, 5, 10, 15]), 5) == 2
    assert ex.count_above(np.array([1, 2]), 100) == 0


def test_replace_negatives():
    original = np.array([-3, 0, 4, -1])
    result = ex.replace_negatives(original)
    np.testing.assert_array_equal(result, [0, 0, 4, 0])
    np.testing.assert_array_equal(original, [-3, 0, 4, -1])  # the input must not be modified


def test_row_totals():
    m = np.array([[1, 2, 3], [4, 5, 6]])
    np.testing.assert_array_equal(ex.row_totals(m), [6, 15])


def test_zscore():
    z = ex.zscore(np.array([2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0]))
    assert abs(z.mean()) < 1e-9
    assert abs(z.std() - 1) < 1e-9


def test_moving_average():
    result = ex.moving_average(np.array([1, 2, 3, 4, 5]), 3)
    np.testing.assert_allclose(result, [2.0, 3.0, 4.0])
