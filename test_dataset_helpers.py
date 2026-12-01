from dataset_helpers import (
    apply_aggregations,
    apply_aggregations_groups,
    count_missing_values,
    filter_data,
    get_fields,
    get_missing_share,
    group_by_attributes,
)

TOY = [
    {'name': 'Alice', 'country': 'USA', 'age': 25},
    {'name': 'Bob', 'country': 'UK', 'age': 30},
    {'name': 'Charlie', 'country': 'USA', 'age': 25},
]
WITH_GAPS = [
    {'id': '1', 'name': 'A', 'gender': 'male'},
    {'id': '2', 'name': 'B', 'founded_year': None},
]


def count_records(records, field):
    return len(records)


def sum_values(records, field):
    total = 0
    for record in records:
        total += record[field]
    return total


def test_fields_order():
    expected = ['id', 'name', 'gender', 'founded_year']
    assert get_fields(WITH_GAPS) == expected, (
        'Поля должны идти в порядке первого появления без повторов'
    )


def test_fields_empty():
    assert get_fields([]) == [], 'Для пустых данных полей нет'


def test_missing_counts():
    expected = {'id': 0, 'name': 0, 'gender': 1, 'founded_year': 2}
    assert count_missing_values(WITH_GAPS) == expected, (
        'Пропуском считается и отсутствующее поле, и значение None'
    )


def test_missing_empty_data():
    assert count_missing_values([]) == {}, (
        'Для пустых данных пропусков нет'
    )


def test_missing_share():
    result = get_missing_share(WITH_GAPS)
    assert result['gender'] == 0.5, 'Доля пропусков: 1 из 2 записей'
    assert result['id'] == 0, 'Если пропусков нет, доля равна 0'
    assert result['founded_year'] == 1, 'Если пропуски везде, доля равна 1'


def test_missing_share_empty_data():
    assert get_missing_share([]) == {}, 'Для пустых данных долей нет'


def test_filter_value():
    result = filter_data(TOY, {'country': 'USA'})
    assert result == [TOY[0], TOY[2]], (
        'Должны остаться записи с нужным значением поля'
    )


def test_filter_function():
    result = filter_data(TOY, {'age': lambda age: age > 26})
    assert result == [TOY[1]], (
        'Условие-функция должно оставлять записи, где она вернула True'
    )


def test_filter_several_conditions():
    conditions = {'country': 'USA', 'age': 25, 'name': 'Bob'}
    assert filter_data(TOY, conditions) == [], (
        'Запись должна подходить под все условия сразу'
    )


def test_filter_empty_conditions():
    assert filter_data(TOY, {}) == TOY, (
        'Без условий должны остаться все записи'
    )


def test_filter_unknown_field():
    assert filter_data(TOY, {'height': 180}) == [], (
        'Если такого поля нет ни у кого, ничего не подходит'
    )


def test_filter_none_with_function():
    data = TOY + [{'name': 'Dan', 'country': 'UK', 'age': None}]
    result = filter_data(data, {'age': lambda age: age > 0})
    assert result == TOY, (
        'Запись с None не подходит под функцию-условие и не вызывает ошибку'
    )


def test_filter_none_condition():
    data = TOY + [{'name': 'Dan', 'country': 'UK', 'age': None}]
    assert filter_data(data, {'age': None}) == [data[3]], (
        'Условие None должно находить записи с пустым полем'
    )


def test_filter_new_list():
    result = filter_data(TOY, {})
    assert result is not TOY, 'Фильтр должен возвращать новый список'


def test_group_toy_example():
    result = group_by_attributes(TOY, ['country', 'age'])
    assert result == {
        ('USA', 25): [TOY[0], TOY[2]],
        ('UK', 30): [TOY[1]],
    }, 'Пример группировки из задания должен совпадать'


def test_group_one_attribute():
    result = group_by_attributes(TOY, ['country'])
    assert result == {
        ('USA',): [TOY[0], TOY[2]],
        ('UK',): [TOY[1]],
    }, 'Ключом группы должен быть кортеж, даже из одного значения'


def test_group_missing_attribute():
    result = group_by_attributes(TOY, ['height'])
    assert result == {(None,): TOY}, (
        'Записи без поля должны попасть в группу с None'
    )


def test_group_empty_data():
    assert group_by_attributes([], ['country']) == {}, (
        'Для пустых данных групп нет'
    )


def test_aggregations_several():
    rules = {'count': (count_records, None), 'sum_age': (sum_values, 'age')}
    assert apply_aggregations(TOY, rules) == {'count': 3, 'sum_age': 80}, (
        'Каждая агрегация должна попасть в результат под своим названием'
    )


def test_aggregations_empty_rules():
    assert apply_aggregations(TOY, {}) == {}, 'Без агрегаций результат пуст'


def test_aggregations_groups():
    rules = {'count': (count_records, None), 'sum_age': (sum_values, 'age')}
    groups = group_by_attributes(TOY, ['country'])
    assert apply_aggregations_groups(groups, rules) == {
        ('USA',): {'count': 2, 'sum_age': 50},
        ('UK',): {'count': 1, 'sum_age': 30},
    }, 'Агрегации должны посчитаться отдельно для каждой группы'
