import statistics


def get_values(data, field):
    """Собирает значения поля из всех записей, пропуская пустые.

    Args:
        data: список плоских словарей.
        field: название поля.

    Returns:
        Список значений поля без None.
    """
    values = []
    for record in data:
        value = record.get(field)
        if value is not None:
            values.append(value)
    return values


def apply_to_values(function, data, field):
    """Применяет функцию ко всем значениям поля.

    Args:
        function: функция, которая получает список значений
        data: список плоских словарей.
        field: название поля.

    Returns:
        Результат функции или None, если значений нет.
    """
    values = get_values(data, field)
    if not values:
        return None
    return function(values)


def count_records(data, field=None):
    """Считает все записи. Поле не используется."""
    return len(data)


def count_values(data, field):
    """Считает записи, в которых поле заполнено."""
    return len(get_values(data, field))


def sum_values(data, field):
    """Считает сумму значений поля (для пустого списка будет 0)."""
    return sum(get_values(data, field))


def mean_value(data, field):
    """Считает среднее значение поля."""
    return apply_to_values(statistics.mean, data, field)


def median_value(data, field):
    """Считает медианное значение поля."""
    return apply_to_values(statistics.median, data, field)


def max_value(data, field):
    """Находит максимальное значение поля."""
    return apply_to_values(max, data, field)


def min_value(data, field):
    """Находит минимальное значение поля."""
    return apply_to_values(min, data, field)


def top_n_records(data, field, n=5):
    """Выбирает n записей с наибольшим значением поля.

    Args:
        data: список плоских словарей.
        field: название поля, по которому сравниваем.
        n: сколько записей вернуть.

    Returns:
        Список записей от большего значения к меньшему.
        Записи без значения поля пропускаются.
    """
    filled = []
    for record in data:
        if record.get(field) is not None:
            filled.append(record)
    filled.sort(key=lambda record: record[field], reverse=True)
    return filled[:n]


def top_n_groups(aggregated_groups, metric, n=5):
    """Выбирает n групп с наибольшим значением метрики.

    Args:
        aggregated_groups: словарь {ключ_группы: {метрика: значение}},
            то есть результат apply_aggregations_groups.
        metric: название метрики, по которой сравниваем.
        n: сколько групп вернуть.

    Returns:
        Список пар (ключ_группы, значение) от большего к меньшему.
        Группы без значения метрики пропускаются.
    """
    pairs = []
    for group_key, metrics in aggregated_groups.items():
        metric_value = metrics.get(metric)
        if metric_value is not None:
            pairs.append((group_key, metric_value))
    pairs.sort(key=lambda pair: pair[1], reverse=True)
    return pairs[:n]
