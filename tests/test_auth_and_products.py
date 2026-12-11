from json import dumps
from unittest.mock import Mock, patch

import pytest
from fastapi.testclient import TestClient

from models.product import Product
from services.products_service import get_products


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv('SESSION_SECRET', 'test-session-secret')
    from main import app

    return TestClient(app, base_url='https://testserver')


@pytest.mark.parametrize('action', ['register', 'login'])
@pytest.mark.parametrize('case', ['short_password', 'wrong_type', 'extra_field', 'malformed_json', 'invalid_encoding'])
def test_auth_validation_hides_input(client, action, case):
    secret = 'private'
    data = {'username': 'test_user', 'password': 'valid-length-password'}
    if action == 'register':
        data.update(first_name='Test', last_name='User', email='user@example.org')

    if case == 'short_password':
        data['password'] = secret if action == 'register' else ''
        data['username'] = 'x'
    elif case == 'wrong_type':
        data['password'] = {'secret': secret}
    elif case == 'extra_field':
        data.update(role='admin')
        data[secret] = 'extra-value'

    body = dumps(data).encode()
    if case == 'malformed_json':
        body = body[:-1] + b', "password": "private"'
    elif case == 'invalid_encoding':
        body = b'{"password":"private\xff"}'

    with (
        patch('common.auth.auth_attempts', {}),
        patch('routers.api.user_routers.register') as register,
        patch('routers.api.user_routers.login') as login,
    ):
        response = client.post(f'/auth/{action}', content=body, headers={'Content-Type': 'application/json'})

    assert response.status_code == 422
    assert secret not in response.text
    assert 'valid-length-password' not in response.text
    assert 'test_user' not in response.text
    assert 'extra-value' not in response.text
    assert response.json() == {
        'detail': [{'loc': ['body'], 'msg': 'Invalid request body', 'type': 'value_error'}]
    }
    register.assert_not_called()
    login.assert_not_called()


def test_auth_openapi_keeps_request_models(client):
    paths = client.get('/openapi.json').json()['paths']
    for action, model in [('register', 'UserCreate'), ('login', 'LoginData')]:
        operation = paths[f'/auth/{action}']['post']
        schema = operation['requestBody']['content']['application/json']['schema']
        assert schema['$ref'] == f'#/components/schemas/{model}'
        assert '422' in operation['responses']

    assert '/products' not in paths


def test_get_products_maps_active_rows():
    rows = [(1, 'A-100', 'Box', None, 1), (2, 'B-200', 'Tape', 'Clear tape', 1)]
    with patch('services.products_service.read_query', return_value=rows) as read_query:
        products = get_products()

    assert products == [
        Product(product_id=1, sku='A-100', name='Box'),
        Product(product_id=2, sku='B-200', name='Tape', description='Clear tape'),
    ]
    read_query.assert_called_once()
    query, params = read_query.call_args.args
    assert 'WHERE is_active = ?' in query
    assert 'ORDER BY sku' in query
    assert params == (True,)


def test_get_products_returns_empty_list():
    with patch('services.products_service.read_query', return_value=[]):
        assert get_products() == []


def test_products_page_escapes_product_fields(client):
    product = Product(product_id=1, sku='A<&', name='Box <b>', description='<script>alert(1)</script>')
    user = Mock(username='shop_user')
    user.is_admin.return_value = True
    with (
        patch('routers.web.web_product_routers.get_products', return_value=[product]),
        patch('routers.web.web_product_routers.get_web_current_user', return_value=user),
    ):
        response = client.get('/products')

    assert response.status_code == 200
    assert 'shop_user' in response.text
    assert 'A&lt;&amp;' in response.text
    assert 'Box &lt;b&gt;' in response.text
    assert '&lt;script&gt;alert(1)&lt;/script&gt;' in response.text
    assert '<script>' not in response.text
    assert 'low-stock threshold' not in response.text.lower()
    assert 'href="/products/' not in response.text


def test_products_page_shows_empty_state(client):
    with patch('routers.web.web_product_routers.get_products', return_value=[]):
        response = client.get('/products')

    assert response.status_code == 200
    assert 'No active products found.' in response.text
