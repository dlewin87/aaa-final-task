def extract_nested_value(obj, keys):
    """Достает значение из вложенных словарей по цепочке ключей.

    Args:
        obj: вложенный словарь.
        keys: список для цепочки ключей

    Returns:
        Значение по этому пути или None, если ключа нет.
    """
    current = obj
    for key in keys:
        if not isinstance(current, dict) or key not in current:
            return None
        current = current[key]
    return current


def process_dictionary_with_config(dictionary, config):
    """Превращает вложенный словарь в плоский в соответствии с конфигом.

    Args:
        dictionary: исходный вложенный словарь.
        config: словарь {атрибут: путь} или {атрибут: (путь, функция)}.

    Returns:
        Плоский словарь {атрибут: значение}. Если значение по пути не найдено,
        то в результате попадает None, а функция к нему не применяется.
    """
    result = {}
    for atr, to_do in config.items():
        if isinstance(to_do, tuple):
            path, function = to_do
        else:
            path, function = to_do, None

        value = extract_nested_value(dictionary, path)
        if value is not None and function is not None:
            value = function(value)
        result[atr] = value
    return result


def process_list_of_dicts_with_config(list_of_dicts, config):
    """Применяет process_dictionary_with_config к каждому словарю в списке.

    Args:
        list_of_dicts: список вложенных словарей.
        config: конфиг в том же формате, что и для одного словаря.

    Returns:
        Список плоских словарей.
    """
    result = []
    for dictionary in list_of_dicts:
        result.append(process_dictionary_with_config(dictionary, config))
    return result


def create_processor(config, list_processor=False):
    """Создает готовый процессор с предзагруженной конфигурацией

    Args:
        config: конфиг для обработки.
        list_processor: в случае, если True, внутрь процессора подается
            process_list_of_dicts_with_config, иначе
            process_dictionary_with_config

    Returns:
        Функцию, которой достаточно передать данные: processor(data).
    """
    def processor(data):
        """Обрабатывает данные с уже заданным конфигом."""
        if list_processor is True:
            return process_list_of_dicts_with_config(data, config)
        return process_dictionary_with_config(data, config)
    return processor
