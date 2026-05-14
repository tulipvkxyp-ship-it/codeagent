"""
Sample code with data processing issues.
"""

import json
import csv
import re


def parse_data(data_string):
    """Parse data with magic numbers and poor error handling."""
    # Magic numbers everywhere
    if len(data_string) > 1000:
        return None

    lines = data_string.split("\n")
    if len(lines) < 5:
        return None

    result = []
    for i in range(0, len(lines), 3):
        if i + 2 < len(lines):
            try:
                value1 = float(lines[i]) * 1.5
                value2 = int(lines[i + 1]) + 100
                value3 = lines[i + 2].strip()

                if value1 > 50.0 and value2 < 200 and len(value3) > 10:
                    result.append({
                        "value1": value1,
                        "value2": value2,
                        "value3": value3,
                        "timestamp": i * 1000,
                    })
            except:
                pass  # Bare except

    return result


def validate_email(email):
    """Validate email with complex regex."""
    # Complex regex that's hard to maintain
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if re.match(pattern, email):
        return True
    return False


def validate_phone(phone):
    """Validate phone with magic numbers."""
    # Remove all non-digits
    digits = re.sub(r'\D', '', phone)

    # Magic numbers for phone validation
    if len(digits) == 10:
        return True
    elif len(digits) == 11 and digits[0] == '1':
        return True
    elif len(digits) == 12 and digits[:2] == '86':
        return True
    else:
        return False


def calculate_statistics(data):
    """Calculate statistics with duplicate code."""
    if not data:
        return None

    # Calculate mean
    total = 0
    count = 0
    for value in data:
        total += value
        count += 1
    mean = total / count

    # Calculate median (duplicate logic)
    sorted_data = sorted(data)
    total = 0
    count = 0
    for value in sorted_data:
        total += value
        count += 1
    if count % 2 == 0:
        median = (sorted_data[count // 2 - 1] + sorted_data[count // 2]) / 2
    else:
        median = sorted_data[count // 2]

    # Calculate mode (more duplicate logic)
    frequency = {}
    for value in data:
        if value in frequency:
            frequency[value] += 1
        else:
            frequency[value] = 1

    max_freq = 0
    mode = None
    for value, freq in frequency.items():
        if freq > max_freq:
            max_freq = freq
            mode = value

    return {
        "mean": mean,
        "median": median,
        "mode": mode,
        "count": count,
    }


class DataTransformer:
    """Data transformer with complex methods."""

    def __init__(self):
        self.data = []
        self.errors = []
        self.warnings = []

    def transform_csv(self, file_path):
        """Transform CSV with long method."""
        try:
            with open(file_path, 'r') as f:
                reader = csv.reader(f)
                headers = next(reader)

                transformed_data = []
                for row_num, row in enumerate(reader, 1):
                    try:
                        # Validate row
                        if len(row) != len(headers):
                            self.errors.append(f"Row {row_num}: Invalid column count")
                            continue

                        # Transform each field
                        transformed_row = {}
                        for i, (header, value) in enumerate(zip(headers, row)):
                            # Clean value
                            cleaned = value.strip()
                            if not cleaned:
                                transformed_row[header] = None
                                continue

                            # Try to convert to number
                            try:
                                if '.' in cleaned:
                                    transformed_row[header] = float(cleaned)
                                else:
                                    transformed_row[header] = int(cleaned)
                            except ValueError:
                                # Keep as string
                                transformed_row[header] = cleaned

                        # Add metadata
                        transformed_row['_row_num'] = row_num
                        transformed_row['_source'] = file_path
                        transformed_row['_timestamp'] = row_num * 1000

                        transformed_data.append(transformed_row)

                    except Exception as e:
                        self.errors.append(f"Row {row_num}: {str(e)}")

                return transformed_data

        except FileNotFoundError:
            self.errors.append(f"File not found: {file_path}")
            return []
        except Exception as e:
            self.errors.append(f"Error reading file: {str(e)}")
            return []

    def transform_json(self, file_path):
        """Transform JSON with complex nested logic."""
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)

            if isinstance(data, list):
                transformed = []
                for i, item in enumerate(data):
                    if isinstance(item, dict):
                        # Transform each field
                        transformed_item = {}
                        for key, value in item.items():
                            if isinstance(value, str):
                                transformed_item[key] = value.strip().lower()
                            elif isinstance(value, (int, float)):
                                transformed_item[key] = value * 2  # Magic number
                            elif isinstance(value, list):
                                transformed_item[key] = [str(v) for v in value]
                            elif isinstance(value, dict):
                                transformed_item[key] = {k: str(v) for k, v in value.items()}
                            else:
                                transformed_item[key] = value

                        transformed_item['_index'] = i
                        transformed.append(transformed_item)
                    else:
                        self.warnings.append(f"Item {i} is not a dictionary")

                return transformed
            elif isinstance(data, dict):
                # Transform single object
                transformed = {}
                for key, value in data.items():
                    if isinstance(value, str):
                        transformed[key] = value.strip().lower()
                    elif isinstance(value, (int, float)):
                        transformed[key] = value * 2
                    elif isinstance(value, list):
                        transformed[key] = [str(v) for v in value]
                    elif isinstance(value, dict):
                        transformed[key] = {k: str(v) for k, v in value.items()}
                    else:
                        transformed[key] = value

                return [transformed]
            else:
                self.errors.append("Invalid JSON structure")
                return []

        except json.JSONDecodeError as e:
            self.errors.append(f"Invalid JSON: {str(e)}")
            return []
        except FileNotFoundError:
            self.errors.append(f"File not found: {file_path}")
            return []
        except Exception as e:
            self.errors.append(f"Error reading JSON: {str(e)}")
            return []

    def merge_data(self, data1, data2):
        """Merge data with complex logic."""
        if not data1 or not data2:
            return data1 or data2 or []

        merged = []
        for item1 in data1:
            if not isinstance(item1, dict):
                continue

            # Find matching item in data2
            for item2 in data2:
                if not isinstance(item2, dict):
                    continue

                # Check if items match (complex condition)
                if (item1.get('id') == item2.get('id') or
                    item1.get('name') == item2.get('name') or
                    item1.get('email') == item2.get('email')):

                    # Merge items
                    merged_item = {}
                    for key in set(list(item1.keys()) + list(item2.keys())):
                        if key in item1 and key in item2:
                            # Both have the key - prefer item1
                            merged_item[key] = item1[key]
                        elif key in item1:
                            merged_item[key] = item1[key]
                        else:
                            merged_item[key] = item2[key]

                    merged.append(merged_item)
                    break
            else:
                # No match found - add item1 as is
                merged.append(item1)

        # Add items from data2 that weren't matched
        matched_ids = {item.get('id') for item in merged if isinstance(item, dict)}
        for item2 in data2:
            if isinstance(item2, dict) and item2.get('id') not in matched_ids:
                merged.append(item2)

        return merged

    def deduplicate(self, data):
        """Remove duplicates with complex logic."""
        if not data:
            return []

        seen = set()
        unique_data = []

        for item in data:
            if not isinstance(item, dict):
                continue

            # Create a hashable key from the item
            key_parts = []
            for k, v in sorted(item.items()):
                if k.startswith('_'):  # Skip metadata
                    continue
                key_parts.append(f"{k}:{v}")

            key = "|".join(key_parts)

            if key not in seen:
                seen.add(key)
                unique_data.append(item)

        return unique_data


class DataValidator:
    """Data validator with many validation methods."""

    def validate_string(self, value, min_length=0, max_length=1000):
        """Validate string value."""
        if not isinstance(value, str):
            return False, "Not a string"
        if len(value) < min_length:
            return False, f"Too short (min: {min_length})"
        if len(value) > max_length:
            return False, f"Too long (max: {max_length})"
        return True, None

    def validate_number(self, value, min_value=None, max_value=None):
        """Validate number value."""
        if not isinstance(value, (int, float)):
            return False, "Not a number"
        if min_value is not None and value < min_value:
            return False, f"Too small (min: {min_value})"
        if max_value is not None and value > max_value:
            return False, f"Too large (max: {max_value})"
        return True, None

    def validate_email(self, email):
        """Validate email format."""
        if not isinstance(email, str):
            return False, "Not a string"

        # Simple email validation
        if '@' not in email:
            return False, "Missing @ symbol"

        parts = email.split('@')
        if len(parts) != 2:
            return False, "Invalid format"

        local, domain = parts
        if not local or not domain:
            return False, "Empty local or domain"

        if '.' not in domain:
            return False, "Invalid domain"

        return True, None

    def validate_date(self, date_string):
        """Validate date format."""
        if not isinstance(date_string, str):
            return False, "Not a string"

        # Check format YYYY-MM-DD
        if len(date_string) != 10:
            return False, "Invalid length"

        if date_string[4] != '-' or date_string[7] != '-':
            return False, "Invalid format"

        try:
            year = int(date_string[:4])
            month = int(date_string[5:7])
            day = int(date_string[8:10])

            if year < 1900 or year > 2100:
                return False, "Invalid year"
            if month < 1 or month > 12:
                return False, "Invalid month"
            if day < 1 or day > 31:
                return False, "Invalid day"

            return True, None
        except ValueError:
            return False, "Invalid numbers"

    def validate_phone(self, phone):
        """Validate phone number."""
        if not isinstance(phone, str):
            return False, "Not a string"

        # Remove all non-digits
        digits = re.sub(r'\D', '', phone)

        if len(digits) < 10:
            return False, "Too short"
        if len(digits) > 15:
            return False, "Too long"

        return True, None
