from prizes_configs import CONFIG_PRIZE, prize_processor

PRIZE = {
    'awardYear': '2001',
    'category': {'en': 'Economic Sciences', 'se': 'Ekonomi'},
    'prizeStatus': 'received',
    'prizeAmount': 10000000,
    'prizeAmountAdjusted': 15547541,
    'motivation': {'en': 'лишнее поле, оно не нужно'},
}
EXPECTED_PRIZE = {
    'prize_amount': 10000000,
    'prize_amount_adjusted': 15547541,
    'award_year': 2001,
    'category_en': 'Economic Sciences',
    'prize_status': 'received',
}


def test_config_attributes():
    expected = {
        'prize_amount',
        'prize_amount_adjusted',
        'award_year',
        'category_en',
        'prize_status',
    }
    assert set(CONFIG_PRIZE) == expected, (
        'В конфиге призов должны быть ровно 5 атрибутов из задания'
    )


def test_prize_full():
    result = prize_processor()([PRIZE])
    assert result == [EXPECTED_PRIZE], (
        'Приз должен превратиться в плоский словарь из 5 полей'
    )


def test_prize_year_is_int():
    result = prize_processor()([PRIZE])
    assert result[0]['award_year'] == 2001, (
        'Год приза должен стать числом, а не строкой'
    )


def test_prize_two_prizes():
    result = prize_processor()([PRIZE, PRIZE])
    assert result == [EXPECTED_PRIZE, EXPECTED_PRIZE], (
        'Каждый приз из списка должен быть обработан'
    )


def test_prize_missing_amounts():
    prize = {
        'awardYear': '1947',
        'category': {'en': 'Peace'},
        'prizeStatus': 'received',
    }
    result = prize_processor()([prize])
    assert result[0]['prize_amount'] is None, (
        'Для отсутствующей суммы приза должно быть None'
    )
    assert result[0]['award_year'] == 1947, (
        'Остальные поля должны обработаться как обычно'
    )


def test_prize_empty_list():
    result = prize_processor()([])
    assert result == [], 'Для пустого списка призов должен вернуться []'
