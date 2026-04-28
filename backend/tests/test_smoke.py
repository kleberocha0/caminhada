from app.core.security import verify_meta_signature
from app.luana.intents import classify


def test_intents_classifica_data():
    assert classify("Quando vai ser a próxima caminhada?") == "datas"


def test_intents_fallback():
    assert classify("oi tudo bem") == "outro"


def test_meta_signature_invalida():
    assert verify_meta_signature("segredo", b"{}", None) is False
    assert verify_meta_signature("segredo", b"{}", "md5=abc") is False


def test_meta_signature_valida():
    import hashlib
    import hmac
    secret, payload = "segredo", b'{"x":1}'
    sig = "sha256=" + hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
    assert verify_meta_signature(secret, payload, sig) is True
