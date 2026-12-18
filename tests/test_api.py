import sys
from types import ModuleType, SimpleNamespace
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)


def test_public_demo(monkeypatch):
    monkeypatch.setenv('ENABLE_LIVE_ASSESSMENT', 'false')
    assert client.get('/health').json() == {'status': 'ok', 'live_enabled': False}
    assert client.get('/').status_code == 200
    assert client.post('/assess', files={'file': ('test.pdf', b'%PDF-1.4')}).status_code == 503


def test_private_contract(monkeypatch):
    token = 'x' * 32
    monkeypatch.setenv('ENABLE_LIVE_ASSESSMENT', 'true')
    monkeypatch.setenv('OPENAI_API_KEY', 'test-not-a-real-key')
    monkeypatch.setenv('DEMO_ACCESS_TOKEN', token)
    headers = {'X-Demo-Token': token}
    files = {'file': ('test.pdf', b'%PDF-1.4')}
    assert client.get('/health').json()['live_enabled']
    assert client.post('/assess', files=files).status_code == 401
    assert client.post('/assess?insurance_type=health', headers=headers, files=files).status_code == 400
    assert client.post('/assess', headers=headers, files={'file': ('fake.pdf', b'not pdf')}).status_code == 400
    assert client.post('/assess', headers=headers, files={'file': ('large.pdf', b'%PDF-' + b'x' * (5 * 1024 * 1024))}).status_code == 413
    # No actual model invocation, no billable API calls.
    fake = ModuleType('agent.underwriting_agent')
    def run(pdf, insurance_type_override=None):
        assert insurance_type_override == 'motor'
        assert pdf.read().startswith(b'%PDF-')
        return SimpleNamespace(insurance_type='motor',decision='REFER',risk_score=6,risk_fields={},scoring_result={},decision_result={},relevant_rules='Example rule',letter='Draft')
    fake.run_underwriting_agent = run
    monkeypatch.setitem(sys.modules, 'agent.underwriting_agent', fake)
    response = client.post('/assess?insurance_type=motor', headers=headers, files=files)
    assert response.status_code == 200, response.text
    assert response.json()['retrieved_rules'] == 'Example rule'
