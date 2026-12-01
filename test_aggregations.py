from aggregations import (
    count_records,
    count_values,
    get_values,
    max_value,
    mean_value,
    median_value,
    min_value,
    sum_values,
    top_n_groups,
    top_n_records,
)
from dataset_helpers import apply_aggregations

PEOPLE = [
    {'name': 'Alice', 'age': 20},
    {'name': 'Bob', 'age': 30},
    {'name': 'Charlie', 'age': 70},
    {'name': 'Dan', 'age': None},
    {'name': 'Eve'},
]
ONLY_GAPS = [{'age': None}, {'name': 'Eve'}]


def test_values_skip_missing():
    assert get_values(PEOPLE, 'age') == [20, 30, 70], (
        'Пустые значения и отсутствующие поля должны пропускаться'
    )


def test_count_records():
    assert count_records(PEOPLE) == 5, 'Должны считаться все записи'


def test_count_values():
    assert count_values(PEOPLE, 'age') == 3, (
        'Должны считаться только записи с заполненным полем'
    )


def test_sum():
    assert sum_values(PEOPLE, 'age') == 120, 'Сумма: 20 + 30 + 70'


def test_mean():
    assert mean_value(PEOPLE, 'age') == 40, (
        'Среднее считается без пустых значений: 120 / 3'
    )


def test_median():
    assert median_value(PEOPLE, 'age') == 30, 'Медиана из 20, 30, 70'


def test_median_even_count():
    data = [{'x': 1}, {'x': 2}, {'x': 3}, {'x': 4}]
    assert median_value(data, 'x') == 2.5, (
        'Для четного числа значений медиана равна среднему двух средних'
    )


def test_max_min():
    assert max_value(PEOPLE, 'age') == 70, 'Максимум из 20, 30, 70'
    assert min_value(PEOPLE, 'age') == 20, 'Минимум из 20, 30, 70'


def test_empty_data():
    assert mean_value([], 'age') is None, 'Среднее пустых данных: None'
    assert median_value([], 'age') is None, 'Медиана пустых данных: None'
    assert max_value([], 'age') is None, 'Максимум пустых данных: None'
    assert min_value([], 'age') is None, 'Минимум пустых данных: None'
    assert sum_values([], 'age') == 0, 'Сумма пустых данных: 0'


def test_only_missing_values():
    assert mean_value(ONLY_GAPS, 'age') is None, (
        'Если значений нет вообще, среднее должно быть None, а не ошибка'
    )
    assert count_values(ONLY_GAPS, 'age') == 0, 'Заполненных значений нет'


def test_top_records():
    result = top_n_records(PEOPLE, 'age', 2)
    assert result == [PEOPLE[2], PEOPLE[1]], (
        'Нужны две записи с наибольшим значением, от большего к меньшему'
    )


def test_top_records_skip_missing():
    result = top_n_records(PEOPLE, 'age', 10)
    assert len(result) == 3, 'Записи без значения не должны попадать в топ'


def test_top_records_default_n():
    data = [{'value': number} for number in range(7)]
    result = top_n_records(data, 'value')
    assert len(result) == 5, 'По умолчанию в топ должны попадать 5 записей'
    assert result[0] == {'value': 6}, 'Первой должна быть наибольшая запись'


def test_top_groups():
    aggregated = {
        ('USA',): {'count': 2},
        ('UK',): {'count': 5},
        ('France',): {'count': 1},
    }
    assert top_n_groups(aggregated, 'count', 2) == [
        (('UK',), 5),
        (('USA',), 2),
    ], 'Нужны две группы с наибольшей метрикой, от большей к меньшей'


def test_top_groups_skip_missing():
    aggregated = {('A',): {'mean': None}, ('B',): {'mean': 3}}
    assert top_n_groups(aggregated, 'mean') == [(('B',), 3)], (
        'Группы без значения метрики не должны попадать в топ'
    )


def test_with_apply_aggregations():
    rules = {
        'count': (count_records, None),
        'mean_age': (mean_value, 'age'),
        'max_age': (max_value, 'age'),
    }
    assert apply_aggregations(PEOPLE, rules) == {
        'count': 5,
        'mean_age': 40,
        'max_age': 70,
    }, 'Функции агрегации должны работать внутри apply_aggregations'
