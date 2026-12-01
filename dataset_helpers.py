def get_fields(data):
    """Возвращает названия всех полей, которые встречаются в записях.

    Args:
        data: список плоских словарей.

    Returns:
        Список названий полей в порядке первого появления.
    """
    fields = []
    seen = set()
    for record in data:
        for field in record:
            if field not in seen:
                seen.add(field)
                fields.append(field)
    return fields


def count_missing_values(data):
    """Считает пропуски в каждом поле.

    Пропуском считается запись, в которой поля нет совсем или оно равно None.

    Args:
        data: список плоских словарей.

    Returns:
        Словарь {название_поля: количество_пропусков}.
    """
    missing = {}
    for field in get_fields(data):
        missing[field] = 0
        for record in data:
            if record.get(field) is None:
                missing[field] += 1
    return missing


def get_missing_share(data):
    """Считает долю пропусков в каждом поле.

    Args:
        data: список плоских словарей.

    Returns:
        Словарь {название_поля: доля_пропусков}, доля от 0 до 1.
    """
    total = len(data)
    shares = {}
    for field, count in count_missing_values(data).items():
        shares[field] = count / total
    return shares


def matches_conditions(record, conditions):
    """Проверяет, подходит ли запись под все условия.

    Условие - это либо значение (поле должно быть равно ему), либо функция
    (она получает значение поля и возвращает True или False).
    Если поля нет или оно равно None, функция-условие не вызывается,
    и запись считается неподходящей

    Args:
        record: плоский словарь.
        conditions: словарь {название_поля: значение_или_функция}.

    Returns:
        True, если запись подходит под все условия, иначе False.
    """
    for field, condition in conditions.items():
        value = record.get(field)
        if callable(condition):
            if value is None or not condition(value):
                return False
        elif value != condition:
            return False
    return True


def filter_data(data, conditions):
    """Оставляет записи, подходящие под все условия.

    Пример: оставить людей, родившихся после 1950 года:
        filter_data(data, {
            'type_': 'person',
            'birth_year': lambda year: year > 1950,
        })

    Args:
        data: список плоских словарей.
        conditions: словарь {название_поля: значение_или_функция}.

    Returns:
        Новый список из подходящих записей.
    """
    result = []
    for record in data:
        if matches_conditions(record, conditions):
            result.append(record)
    return result


def group_by_attributes(data, attributes):
    """Группирует записи по значениям полей.

    Пример: group_by_attributes(data, ['country', 'age']) вернет
    {('USA', 25): [...], ('UK', 30): [...]}.
    Значения полей, по которым группируем, должны быть неизменяемыми
    (строки, числа, None), а не списками.

    Args:
        data: список плоских словарей.
        attributes: список названий полей для группировки.

    Returns:
        Словарь {кортеж_значений: список_записей}.
    """
    groups = {}
    for record in data:
        key_values = []
        for attribute in attributes:
            key_values.append(record.get(attribute))
        key = tuple(key_values)

        groups[key] = groups.get(key, [])
        groups[key].append(record)
    return groups


def apply_aggregations(data, aggregations):
    """Применяет несколько агрегаций к списку записей.


    Args:
        data: список плоских словарей.
        aggregations: словарь {название_результата: (функция, поле)}.

    Returns:
        Словарь {название_результата: значение}.
    """
    result = {}
    for name, rule in aggregations.items():
        function, field = rule
        result[name] = function(data, field)
    return result


def apply_aggregations_groups(groups, aggregations):
    """Применяет агрегации к каждой группе после group_by_attributes.

    Args:
        groups: словарь {ключ_группы: список_записей}.
        aggregations: словарь {название_результата: (функция, поле)}.

    Returns:
        Словарь {ключ_группы: {название_результата: значение}}.
    """
    result = {}
    for key, group in groups.items():
        result[key] = apply_aggregations(group, aggregations)
    return result
