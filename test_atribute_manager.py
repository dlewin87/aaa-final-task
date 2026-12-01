from atribute_manager import add_attribute, remove_attribute

DATA = [
    {'id': '1', 'prizes': [1, 2]},
    {'id': '2', 'prizes': [1]},
]


def count_prizes(record):
    return len(record['prizes'])


def test_add_attribute():
    result = add_attribute(DATA, 'num_prizes', count_prizes)
    assert result == [
        {'id': '1', 'prizes': [1, 2], 'num_prizes': 2},
        {'id': '2', 'prizes': [1], 'num_prizes': 1},
    ], 'Каждая запись должна получить новое поле со своим значением'


def test_add_keeps_original():
    add_attribute(DATA, 'num_prizes', count_prizes)
    assert 'num_prizes' not in DATA[0], (
        'Исходные данные не должны меняться'
    )


def test_add_overwrites_existing():
    result = add_attribute(DATA, 'id', lambda record: 'new')
    assert result[0]['id'] == 'new', (
        'Существующее поле должно перезаписываться'
    )


def test_add_empty_data():
    assert add_attribute([], 'num_prizes', count_prizes) == [], (
        'Для пустых данных результат пуст'
    )


def test_remove_attribute():
    result = remove_attribute(DATA, 'prizes')
    assert result == [{'id': '1'}, {'id': '2'}], (
        'Поле должно удалиться из каждой записи'
    )


def test_remove_missing_attribute():
    result = remove_attribute(DATA, 'height')
    assert result == DATA, (
        'Удаление несуществующего поля не должно менять записи и давать ошибку'
    )


def test_remove_keeps_original():
    remove_attribute(DATA, 'prizes')
    assert 'prizes' in DATA[0], 'Исходные данные не должны меняться'
