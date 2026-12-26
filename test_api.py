from app import validate

def test_ok():
    assert validate({"name": "A", "email": "a@b.co", "message": "Hi"})

def test_bad():
    assert not validate({"name": "A", "email": "bad", "message": "Hi"})
    assert not validate([])
