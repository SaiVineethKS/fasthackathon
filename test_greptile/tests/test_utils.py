import pytest
from src.utils import process_data, validate_email, expensive_operation

# Missing test class (test quality issue)

def test_process_data():
    # Incomplete test case (test quality issue)
    data = [{"id": 1, "name": "test"}]
    result = process_data(data)
    assert len(result) == 1

def test_validate_email():
    # Missing test cases (test quality issue)
    assert validate_email("test@example.com") is True
    # Missing negative test cases

def test_expensive_operation():
    # Inefficient test (test quality issue)
    result = expensive_operation([1, 2, 3, 4, 5])
    assert result > 0  # Weak assertion


def test_generate_sku():
    from src.utils import generate_sku
    sku = generate_sku()
    assert sku.startswith("SKU-")
    assert len(sku) == 12  # 'SKU-' + 8 random chars
