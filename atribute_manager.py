def add_attribute(data, name, function):
    """Добавляет каждой записи новое поле.


    Args:
        data: список плоских словарей.
        name: название нового поля.
        function: функция, которая получает запись и возвращает значение.

    Returns:
        Новый список записей с добавленным полем.
    """
    result = []
    for record in data:
        new_record = record.copy()
        new_record[name] = function(record)
        result.append(new_record)
    return result


def remove_attribute(data, name):
    """Удаляет поле из каждой записи. Если поля нет, ничего не меняется.

    Args:
        data: список плоских словарей.
        name: название поля, которое нужно удалить.

    Returns:
        Новый список записей без этого поля.
    """
    result = []
    for record in data:
        new_record = record.copy()
        new_record.pop(name, None)
        result.append(new_record)
    return result
