import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.validators import validate_inn, normalize_url, clean_text

def test_validate_inn():
    assert validate_inn('1234567890') == True
    assert validate_inn('123456789012') == True
    assert validate_inn('123') == False
    assert validate_inn('abc') == False
    assert validate_inn('') == False

def test_normalize_url():
    assert normalize_url('example.com') == 'https://example.com'
    assert normalize_url('http://example.com') == 'http://example.com'
    assert normalize_url('https://example.com/') == 'https://example.com'
    assert normalize_url('') == ''

def test_clean_text():
    assert clean_text('  Hello   World  ') == 'Hello World'
    assert clean_text('Test\nLine') == 'Test Line'
    assert clean_text('') == ''
    assert clean_text('Special@chars.com') == 'Special@chars.com'

if __name__ == '__main__':
    test_validate_inn()
    test_normalize_url()
    test_clean_text()
    print("Все тесты прошли успешно!")