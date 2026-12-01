from laureates_configs import (
    org_processor,
    person_processor,
    process_orgs,
    process_persons,
    process_year,
)

PERSON_PRIZE = {
    'awardYear': '2001',
    'category': {'en': 'Economic Sciences'},
    'prizeStatus': 'received',
    'prizeAmount': 10000000,
    'prizeAmountAdjusted': 15547541,
}
PERSON = {
    'id': '745',
    'knownName': {'en': 'A. Michael Spence', 'se': 'A. Michael Spence'},
    'gender': 'male',
    'birth': {
        'date': '1943-11-07',
        'place': {
            'country': {'en': 'USA'},
            'countryNow': {'en': 'USA'},
        },
    },
    'nobelPrizes': [PERSON_PRIZE],
}
EXPECTED_PERSON = {
    'id': '745',
    'name': 'A. Michael Spence',
    'gender': 'male',
    'birth_year': 1943,
    'country_birth': 'USA',
    'country_now': 'USA',
    'prizes_relevant': [{
        'prize_amount': 10000000,
        'prize_amount_adjusted': 15547541,
        'award_year': 2001,
        'category_en': 'Economic Sciences',
        'prize_status': 'received',
    }],
}

ORG_PRIZE = {
    'awardYear': '1947',
    'category': {'en': 'Peace'},
    'prizeStatus': 'received',
    'prizeAmount': 146115,
    'prizeAmountAdjusted': 3685518,
}
ORG = {
    'id': '509',
    'orgName': {'en': 'American Friends Service Committee'},
    'founded': {
        'date': '1917-00-00',
        'place': {
            'country': {'en': 'USA'},
            'countryNow': {'en': 'USA'},
        },
    },
    'nobelPrizes': [ORG_PRIZE],
}
EXPECTED_ORG = {
    'id': '509',
    'name': 'American Friends Service Committee',
    'founded_year': 1917,
    'country_founded': 'USA',
    'country_now': 'USA',
    'prizes_relevant': [{
        'prize_amount': 146115,
        'prize_amount_adjusted': 3685518,
        'award_year': 1947,
        'category_en': 'Peace',
        'prize_status': 'received',
    }],
}


def test_year_full_date():
    assert process_year('1943-11-07') == 1943, (
        'Из полной даты должен получиться год как число'
    )


def test_year_incomplete_date():
    assert process_year('1917-00-00') == 1917, (
        'Неполная дата с нулевым месяцем тоже должна давать год'
    )


def test_person_full():
    result = person_processor()(PERSON)
    assert result == EXPECTED_PERSON, (
        'Человек должен превратиться в плоский словарь из 7 полей'
    )


def test_person_two_prizes():
    person = dict(PERSON, nobelPrizes=[PERSON_PRIZE, ORG_PRIZE])
    result = person_processor()(person)
    assert len(result['prizes_relevant']) == 2, (
        'Все призы лауреата должны попасть в prizes_relevant'
    )


def test_person_missing_fields():
    person = {'id': '1', 'knownName': {'en': 'Test Person'}}
    result = person_processor()(person)
    assert result == {
        'id': '1',
        'name': 'Test Person',
        'gender': None,
        'birth_year': None,
        'country_birth': None,
        'country_now': None,
        'prizes_relevant': None,
    }, 'Для отсутствующих полей человека должно быть None'


def test_org_full():
    result = org_processor()(ORG)
    assert result == EXPECTED_ORG, (
        'Организация должна превратиться в плоский словарь из 6 полей'
    )


def test_org_missing_founded():
    org = {'id': '2', 'orgName': {'en': 'Test Org'}}
    result = org_processor()(org)
    assert result['founded_year'] is None, (
        'Если даты основания нет, founded_year должен быть None'
    )
    assert result['country_founded'] is None, (
        'Если места основания нет, страна должна быть None'
    )


def test_ready_person_processor():
    assert process_persons(PERSON) == EXPECTED_PERSON, (
        'Готовый process_persons должен работать как person_processor()'
    )


def test_ready_org_processor():
    assert process_orgs(ORG) == EXPECTED_ORG, (
        'Готовый process_orgs должен работать как org_processor()'
    )
