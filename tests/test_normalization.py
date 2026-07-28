import pytest
from nexus_tts.pipeline import TTSPipeline
from nexus_tts.types import TTSToken

@pytest.fixture
def pipeline():
    return TTSPipeline(debug=True)

def test_number_standard_reading(pipeline):
    res = pipeline.process("I have 123 apples.")
    assert "one hundred twenty-three" in res

def test_number_otp_reading(pipeline):
    res = pipeline.process("Your OTP is 123456.")
    assert "one two three four five six" in res

def test_number_phone_reading(pipeline):
    res = pipeline.process("Call me at 9876543210.")
    assert "nine eight seven six five four three two one zero" in res

def test_currency_usd(pipeline):
    res = pipeline.process("It costs $12.99.")
    assert "twelve dollars and ninety-nine cents" in res

def test_currency_inr(pipeline):
    res = pipeline.process("Price is ₹150.")
    assert "one hundred fifty rupees" in res

def test_currency_inr_large(pipeline):
    res = pipeline.process("Price is ₹2,45,000.")
    assert "two lakh forty-five thousand rupees" in res

def test_measurement_expansion(pipeline):
    res = pipeline.process("Drive 15 km at 10 mhz.")
    assert "fifteen kilometers" in res
    assert "ten megahertz" in res

def test_date_reading(pipeline):
    res = pipeline.process("Date: 28/07/2026.")
    assert "twenty-eighth July twenty twenty-six" in res

def test_time_reading(pipeline):
    res = pipeline.process("Meet at 10:45.")
    assert "ten forty-five" in res

def test_fraction_reading(pipeline):
    res = pipeline.process("Add 1/2 cup.")
    assert "one half" in res

def test_internet_urls(pipeline):
    res = pipeline.process("Visit github.com")
    assert "github dot com" in res

def test_developer_hex(pipeline):
    res = pipeline.process("Address 0x1A4F.")
    assert "hex 1 A 4 F" in res

def test_developer_binary(pipeline):
    res = pipeline.process("Bits 0b1010.")
    assert "binary 1 0 1 0" in res

def test_developer_version(pipeline):
    res = pipeline.process("Update to v2.3.1.")
    assert "version two point three point one" in res

def test_repetition_protection(pipeline):
    # Should space out the characters to prevent hallucination without losing text
    res = pipeline.process("AAAAAAAAAAAA")
    assert "A A A A A" in res
