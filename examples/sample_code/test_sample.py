"""
Sample test file for demonstration purposes.
"""

import pytest
from examples.sample_code.complex_functions import (
    process_order,
    OrderProcessor,
)
from examples.sample_code.data_processing import (
    parse_data,
    validate_email,
    validate_phone,
    calculate_statistics,
    DataTransformer,
    DataValidator,
)


class TestComplexFunctions:
    """Tests for complex functions."""

    def test_process_order_basic(self):
        """Test basic order processing."""
        order_data = {"total": 100}
        user_data = {"is_premium": False}
        payment_data = {"method": "cash"}
        shipping_data = {"express": False}
        discount_data = {"code": None}
        tax_data = {"exempt": False}

        result = process_order(
            order_data, user_data, payment_data, shipping_data, discount_data, tax_data
        )
        assert result is not None

    def test_order_processor_creation(self):
        """Test OrderProcessor creation."""
        processor = OrderProcessor()
        assert processor is not None
        assert hasattr(processor, 'orders')
        assert hasattr(processor, 'users')


class TestDataProcessing:
    """Tests for data processing functions."""

    def test_parse_data_valid(self):
        """Test parsing valid data."""
        data_string = "10.5\n50\nhello world\n20.0\n100\ntest data"
        result = parse_data(data_string)
        assert isinstance(result, list)

    def test_parse_data_empty(self):
        """Test parsing empty data."""
        result = parse_data("")
        assert result is None

    def test_validate_email_valid(self):
        """Test valid email validation."""
        assert validate_email("test@example.com") is True

    def test_validate_email_invalid(self):
        """Test invalid email validation."""
        assert validate_email("invalid-email") is False

    def test_validate_phone_valid(self):
        """Test valid phone validation."""
        assert validate_phone("1234567890") is True

    def test_validate_phone_invalid(self):
        """Test invalid phone validation."""
        assert validate_phone("123") is False

    def test_calculate_statistics(self):
        """Test statistics calculation."""
        data = [1, 2, 3, 4, 5]
        result = calculate_statistics(data)
        assert result is not None
        assert result["mean"] == 3.0

    def test_calculate_statistics_empty(self):
        """Test statistics with empty data."""
        result = calculate_statistics([])
        assert result is None


class TestDataTransformer:
    """Tests for DataTransformer."""

    def test_transformer_creation(self):
        """Test DataTransformer creation."""
        transformer = DataTransformer()
        assert transformer is not None
        assert transformer.data == []

    def test_deduplicate(self):
        """Test deduplication."""
        transformer = DataTransformer()
        data = [
            {"id": 1, "name": "test"},
            {"id": 1, "name": "test"},
            {"id": 2, "name": "other"},
        ]
        result = transformer.deduplicate(data)
        assert len(result) == 2


class TestDataValidator:
    """Tests for DataValidator."""

    def test_validator_creation(self):
        """Test DataValidator creation."""
        validator = DataValidator()
        assert validator is not None

    def test_validate_string_valid(self):
        """Test valid string validation."""
        validator = DataValidator()
        valid, error = validator.validate_string("hello", min_length=1, max_length=10)
        assert valid is True
        assert error is None

    def test_validate_string_too_short(self):
        """Test string too short."""
        validator = DataValidator()
        valid, error = validator.validate_string("", min_length=1)
        assert valid is False
        assert "Too short" in error

    def test_validate_number_valid(self):
        """Test valid number validation."""
        validator = DataValidator()
        valid, error = validator.validate_number(5, min_value=1, max_value=10)
        assert valid is True

    def test_validate_number_out_of_range(self):
        """Test number out of range."""
        validator = DataValidator()
        valid, error = validator.validate_number(15, min_value=1, max_value=10)
        assert valid is False
