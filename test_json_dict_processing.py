from json_dict_processing import (
    create_processor,
    extract_nested_value,
    process_dictionary_with_config,
    process_list_of_dicts_with_config,
)

PERSON = {
    'id': '745',
    'knownName': {'en': 'A. Michael Spence'},
    'birth': {
        'date': '1943-11-07',
        'place': {'country': {'en': 'USA'}},
    },
}
ORG = {
    'id': '509',
    'orgName': {'en': 'American Friends Service Committee'},
}


def get_year(date):
    return int(date[:4])


def test_extract_deep_value():
    keys = ['birth', 'place', 'country', 'en']
    result = extract_nested_value(PERSON, keys)
    assert result == 'USA', (
        'Значение должно находиться по всей цепочке ключей'
    )


def test_extract_top_level():
    result = extract_nested_value(PERSON, ['id'])
    assert result == '745', (
        'Значение верхнего уровня должно находиться по одному ключу'
    )


def test_extract_missing_key():
    result = extract_nested_value(ORG, ['birth', 'date'])
    assert result is None, (
        'Для отсутствующего ключа должно вернуться None, а не ошибка'
    )


def test_extract_path_into_string():
    # 'id' - это строка, внутрь строки идти нельзя
    result = extract_nested_value(PERSON, ['id', 'en'])
    assert result is None, (
        'Если путь ведет внутрь строки, должно вернуться None'
    )


def test_extract_none_in_middle():
    result = extract_nested_value({'birth': None}, ['birth', 'date'])
    assert result is None, (
        'Если на пути лежит None, должно вернуться None, а не ошибка'
    )


def test_extract_empty_keys():
    result = extract_nested_value(PERSON, [])
    assert result == PERSON, 'При пустом пути должен вернуться сам объект'


def test_dict_raw_value():
    config = {'name': ['knownName', 'en']}
    result = process_dictionary_with_config(PERSON, config)
    assert result == {'name': 'A. Michael Spence'}, (
        'Значение без функции должно браться как есть'
    )


def test_dict_with_function():
    config = {'birth_year': (['birth', 'date'], get_year)}
    result = process_dictionary_with_config(PERSON, config)
    assert result == {'birth_year': 1943}, (
        'Значение должно обрабатываться функцией из конфига'
    )


def test_dict_several_attributes():
    config = {
        'id': ['id'],
        'country': ['birth', 'place', 'country', 'en'],
        'birth_year': (['birth', 'date'], get_year),
    }
    result = process_dictionary_with_config(PERSON, config)
    assert result == {'id': '745', 'country': 'USA', 'birth_year': 1943}, (
        'Все поля из конфига должны попасть в результат'
    )


def test_dict_missing_value():
    config = {'name': ['knownName', 'en']}
    result = process_dictionary_with_config(ORG, config)
    assert result == {'name': None}, (
        'Для отсутствующего поля в результате должно быть None'
    )


def test_dict_no_function_for_missing():
    def fail_if_called(value):
        raise AssertionError('Функцию нельзя вызывать для отсутствующего поля')

    config = {'birth_year': (['birth', 'date'], fail_if_called)}
    result = process_dictionary_with_config(ORG, config)
    assert result == {'birth_year': None}, (
        'Для отсутствующего поля должно быть None, функция не вызывается'
    )


def test_dict_empty_config():
    result = process_dictionary_with_config(PERSON, {})
    assert result == {}, 'При пустом конфиге результат должен быть пустым'


def test_list_every_dict():
    config = {'id': ['id']}
    result = process_list_of_dicts_with_config([PERSON, ORG], config)
    assert result == [{'id': '745'}, {'id': '509'}], (
        'Каждый словарь из списка должен быть обработан'
    )


def test_list_empty():
    result = process_list_of_dicts_with_config([], {'id': ['id']})
    assert result == [], 'Для пустого списка должен вернуться пустой список'


def test_processor_one_dict_by_default():
    processor = create_processor({'id': ['id']})
    assert processor(PERSON) == {'id': '745'}, (
        'Без list_processor процессор должен обрабатывать один словарь'
    )


def test_processor_list_mode():
    processor = create_processor({'id': ['id']}, list_processor=True)
    result = processor([PERSON, ORG])
    assert result == [{'id': '745'}, {'id': '509'}], (
        'С list_processor=True процессор должен обрабатывать список'
    )


def test_processor_own_config():
    id_processor = create_processor({'id': ['id']})
    name_processor = create_processor({'name': ['knownName', 'en']})
    assert id_processor(PERSON) == {'id': '745'}, (
        'Первый процессор должен использовать свой конфиг'
    )
    assert name_processor(PERSON) == {'name': 'A. Michael Spence'}, (
        'Второй процессор должен использовать свой конфиг'
    )
