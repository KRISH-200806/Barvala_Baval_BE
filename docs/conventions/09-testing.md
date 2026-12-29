# Testing

- Date: 2025-11-26
- Author(s): [Mukhammad Karimov](@heykarimoff), [Ibrohim Ermatov](@Ibrohimbek)
- Status: `Active`

> **Kathiriya-Parivar-Backend note:** this doc mixes two folder layouts (app-local
> `apps/<app>/tests/` with `core.test.APITestCase`, and top-level `tests/unit/`,
> `tests/integration/`, `tests/functional/`). Neither is authoritative here —
> [`08-folder-structure.md`](08-folder-structure.md) is, which mandates top-level
> `tests/system/<app_name>/` mirroring the app, using plain `pytest` +
> `pytest-django` (see `apps/users` and `tests/system/users/` for the reference
> implementation). Treat the rest of this doc as guidance on test *content*
> (isolation, freezing time, mocking), not folder layout.

## Table of Contents

- [Testing](#testing)
- [Test folder structure](#test-folder-structure)
- [Test module names for unit and integration tests](#test-module-names-for-unit-and-integration-tests)
- [Test module names for functional tests](#test-module-names-for-functional-tests)
- [Test class structure](#test-class-structure)
- [Isolation](#isolation)
- [Freeze or inject time for tests](#freeze-or-inject-time-for-tests)
- [Unit test method structure](#unit-test-method-structure)
- [Functional test method structure](#functional-test-method-structure)
- [Don't use numbered variables](#dont-use-numbered-variables)

## Testing

> **Shift Left Testing Philosophy**: Write tests early in the development cycle, not as an afterthought. Tests should guide design and catch issues before they reach production.
```
        ┌─────────────────┐
        │   E2E Tests     │  ← 5-10% (Selenium, Playwright)
        │   (Very Slow)   │     ~30-60s per test
        │   Cost: High    │
        ├─────────────────┤
        │  Integration    │  ← 20-30% (API, DB, Services)
        │     Tests       │     ~1-5s per test
        │  Cost: Medium   │
        ├─────────────────┤
        │   Unit Tests    │  ← 60-70% (Functions, Classes)
        │   (Very Fast)   │     ~0.01-0.1s per test
        │  Cost: Low      │
        └─────────────────┘
```


> **Unit vs Integration Tests**: In this project, we don't strictly separate unit and integration tests. We don't mock the Django ORM or database - most tests interact with the real database using Django's test database. Tests are organized by functionality rather than by type. Some tests may not touch the database at all (pure unit tests), while others may involve database operations (integration-like tests), but both live in the same test structure.

### 4.1 Test Structure and Organization

#### 4.1.1 Test directory structure

Tests are organized within each app's directory, mirroring the application module structure.

```
apps/customer/
├── models.py
├── views.py
├── serializers.py
├── services.py
└── tests/
    ├── __init__.py
    ├── fixtures/
    │   ├── shared/           # Shared fixtures across multiple test classes
    │   └── test_specific/    # Test-specific fixtures
    ├── views/
    │   ├── test_customer_create.py
    │   └── test_customer_list.py
    ├── models/
    │   └── test_customer_model.py
    ├── services/
    │   └── test_create_customer.py
    └── serializers/
        └── test_customer_serializer.py

```

**Fixture Guidelines:**
- **Shared fixtures** (`fixtures/shared/`): Common fixtures used across multiple test classes. **Do not modify shared fixtures** to fit a specific test case. Keep only one JSON object per file (see [4.10.3](#4103-keep-only-one-object-per-file-in-shared-fixtures)).
- **Test-specific fixtures** (`fixtures/test_specific/`): If a test needs different data, create a new fixture specific to that test rather than modifying shared fixtures.
- **Rationale**: Modifying shared fixtures can break other tests that depend on them. Keep shared fixtures stable and create new ones when needed.

#### 4.1.2 Test module naming conventions

**For unit tests (default)**: Mirror the application module structure.

```
# Application module
apps/customer/services/create_customer.py

# Test module (unit test by default)
apps/customer/tests/services/test_create_customer.py
```


#### 4.1.3 Use APITestCase for API tests

All API test classes should inherit from `core.test.APITestCase` which provides multi-tenant support:

```python
from core.test import APITestCase

class TestCustomerRegistration(APITestCase):
    def test_registers_customer_successfully(self):
        pass
```

#### 4.1.4 Test class structure

For each object being tested, use a test class to group its tests.
But this is not required. Test can we written without class wrapper.

```python
from somewhere import some_function


class TestSomeFunction:
    def test_does_something_in_a_certain_way(self):
        ...

    def test_does_something_in_a_different_way(self):
        ...
```


#### 4.1.5 Use descriptive test method names

Test method names should clearly describe what is being tested and the expected outcome.

Bad example:

```python
def test_order(self):
    pass

def test_order_2(self):
    pass
```

Good example:

```python
def test_creates_order_successfully(self):
    pass

def test_returns_400_when_customer_is_invalid(self):
    pass
```

#### 4.1.6 Use docstrings for complex test scenarios

Complex test methods should have docstrings explaining the test case and expected behavior.

```python
def test_cancels_order_with_pending_settlement(self):
    """
    Test canceling an order when settlement is in pending status.
    Should succeed and update order status to cancelled.
    """
    pass

def test_fails_to_cancel_order_with_paid_settlement(self):
    """
    Test canceling an order when settlement is already paid.
    Should fail with 400 error and appropriate message.
    """
    pass
```

### 4.2 Unit Test Method Structure (AAA Pattern)

A unit test has three steps:

- **ARRANGE**: Put the world in the right state for the test
- **ACT**: Call the unit under test (and possibly capture its output)
- **ASSERT**: Check that the right output was returned (or the right calls to collaborators were made)

To aid readability, organize your test methods in this way, adding a blank line between each step:

```python
class TestCalculateDriverPay:
    def test_calculates_pay_correctly(self):
        # ARRANGE
        load_pay = Decimal("1000.00")
        percentage = Decimal("0.60")

        # ACT
        result = calculate_driver_pay(load_pay, percentage)

        # ASSERT
        assert result == Decimal("600.00")
```

This applies less to integration tests which can make many calls to the system.

### 4.3 Integration Test Method Structure

For integration tests, use comments and blank lines to ensure each step is easily understandable:

```python
def test_customer_registration_workflow(support_client):
    # Create a customer account with billing information
    customer_data = {
        "name": "ACME Corp",
        "email": "billing@acme.com",
        "mc_number": "123456"
    }

    # Submit registration form
    response = support_client.post("/api/v1/customers/", customer_data)
    response.assert_status_ok()

    # Verify customer was created with correct data
    customer = Customer.objects.get(email="billing@acme.com")
    assert customer.name == "ACME Corp"
    assert customer.mc_number == "123456"

    # Verify welcome email was sent
    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == ["billing@acme.com"]
```

#### 4.3.1 Pass query params as dictionary

Bad example:

```python
def test_lists_orders(api_client):
    response = api_client.get("/api/v1/orders/?page=1&page_size=20")
```

Good example:

```python
def test_lists_orders(api_client):
    query_params = {"page": 1, "page_size": 20}
    response = api_client.get("/api/v1/orders/", query_params)
```

### 4.4 Test Isolation

Don't assume that tests using the database are fully isolated from each other. Your tests should not make assertions about the global state of the database.

**Bad example:**

```python
def test_creates_only_one_order():
    create_order(customer_id=1)
    # This assumes no other tests created orders
    assert Order.objects.count() == 1  # WRONG!
```

**Good example:**

```python
def test_creates_order_successfully():
    order = create_order(customer_id=1)
    # Assert on the specific object, not global state
    assert order.customer_id == 1
    assert order.status == Order.Status.BOOKED
```

**Why?** While most tests are isolated (run in separate database transactions), some tests use `transaction=true` marker which doesn't run in a transaction. When running tests concurrently, these can interfere with each other.

### 4.5 Freeze or Inject Time for Tests

Don't let tests or the system-under-test call the system clock unless it is being explicitly controlled using a tool like [freezegun](https://github.com/spulec/freezegun).

This guards against date-related test bugs which often manifest if your test suite runs near midnight or during DST transitions.


Use freezegun:

```python
from freezegun import freeze_time

class TestOrderExpiry(APITestCase):
    @freeze_time("2024-01-05 12:00:00")
    def test_order_expires_after_deadline(self):
        """Test order expiry when current time is after deadline"""
        order = create_order(expires_at="2024-01-10 12:00:00")

        # Move time forward past deadline
        with freeze_time("2024-01-11 12:00:00"):
            response = self.client.get(f"/api/v1/orders/{order.id}/")
            assert response.json()["is_expired"] is True
```

Use this technique to test behavior at tricky times such as midnight on DST offset dates.

### 4.6 Don't Use Numbered Variables

Avoid numbering variables in tests:

**Bad example:**

```python
import pytest
from model_bakery import baker
from user.models import Account

@pytest.mark.django_db
def test_something():
    account1 = baker.make(Account)
    account2 = baker.make(Account)
    ...
```

There's _always_ a better naming that avoids numeric suffixes and more clearly expresses intent.

**Good example (using iterable):**

```python
import pytest
from model_bakery import baker
from user.models import Account

@pytest.mark.django_db
def test_processes_multiple_accounts():
    accounts = baker.make(Account, _quantity=2)
    ...
    # some action happens to the accounts
    ...
    for account in accounts:
        assert account.action_happened
```

**Good example (using distinguishing features):**

```python
import pytest
from model_bakery import baker
from user.models import Account

@pytest.mark.django_db
def test_processes_accounts_by_status():
    withdrawn_account = baker.make(Account, status=Account.Status.WITHDRAWN)
    active_account = baker.make(Account, status=Account.Status.ACTIVE)
    accounts = [withdrawn_account, active_account]
    ...
    # some action happens to the accounts
    ...
    assert active_account.action_happened
    assert not withdrawn_account.action_happened
```

### 4.7 Fixtures and Test Data

#### 4.7.1 Use shared fixtures to reduce duplication

Create shared fixtures for commonly used data to avoid duplication across test files. Keep only one JSON object per file in shared fixtures (see [4.10.3](#4103-keep-only-one-object-per-file-in-shared-fixtures) for details).

```
apps/customer/tests/fixtures/
├── shared/
│   ├── user_admin.json     # Single admin user
│   ├── user_support.json   # Single support user
│   ├── mc_number.json      # Single MC number
│   └── customer_base.json  # Single basic customer
└── test_specific/
    ├── test_customer_create/
    │   └── customer_special.json
    └── test_customer_list/
        └── customer_list.json  # Can have multiple objects for list tests
```

Bad example (duplicated fixtures):

```python
# tests/customer/test_customer_create.py
class TestCustomerCreate(APITestCase):
    fixtures = ["tests/customer/fixtures/test_customer_create/user.json"]

# tests/customer/test_customer_list.py
class TestCustomerList(APITestCase):
    fixtures = ["tests/customer/fixtures/test_customer_list/user.json"]  # Duplicate!
```

Good example (shared fixtures):

```python
# tests/customer/test_customer_create.py
class TestCustomerCreate(APITestCase):
    fixtures = [
        "apps/customer/tests/fixtures/shared/user.json",
        "apps/customer/tests/fixtures/test_specific/test_customer_create/customer_special.json"
    ]

# tests/customer/test_customer_list.py
class TestCustomerList(APITestCase):
    fixtures = [
        "apps/customer/tests/fixtures/shared/user.json",
        "apps/customer/tests/fixtures/test_specific/test_customer_list/customer_list.json"
    ]
```

#### 4.7.2 Use meaningful fixture file names

Fixture file names should clearly indicate what data they contain.

Bad example:

```
fixtures/
├── data1.json
├── test_data.json
└── fixture.json
```

Good example:

```
fixtures/
├── customer.json
├── driver.json
├── company.json
└── vehicle.json
```

#### 4.7.3 Avoid overloading tests with unnecessary fixtures

1. Do not include any fixture that doesn't play any role in testing except if it is a required foreign key.
2. Do not copy&paste fixtures from other tests - check and modify them to cover your specific case.

### 4.8 Multi-tenant Testing

#### 4.8.1 Use APITestCase for tenant-aware tests

The `core.test.APITestCase` automatically handles tenant setup and teardown:

```python
from core.test import APITestCase

class TestOrderCreate(APITestCase):
    def test_creates_order_in_tenant_schema(self):
        # Test runs in isolated tenant schema
        response = self.client.post("/api/v1/orders/", data)
```

#### 4.8.2 Debugging multi-tenant tests

For debugging, use `self.debug_mode = True` to enable breakpoints:

```python
from core.test import APITestCase

class TestOrderCreate(APITestCase):
    def setUp(self):
        super().setUp()
        self.debug_mode = True  # Enables breakpoint support

    def test_creates_order(self):
        breakpoint()  # This will now work
        response = self.client.post("/api/v1/orders/", data)
```

### 4.9 Testing Tools and Best Practices

#### 4.9.1 Use pytest for advanced testing features

While Django's unittest is the default, pytest can be used for more advanced features:

```python
# pytest.ini
[tool:pytest]
DJANGO_SETTINGS_MODULE = tms_backend.settings_test
python_files = tests.py test_*.py *_tests.py
addopts = --tb=short --strict-markers

# Example pytest test
import pytest
from decimal import Decimal

@pytest.mark.parametrize("load_pay,percentage,expected", [
    (Decimal("1000.00"), Decimal("0.60"), Decimal("600.00")),
    (Decimal("1500.00"), Decimal("0.70"), Decimal("1050.00")),
])
def test_calculate_driver_pay(load_pay, percentage, expected):
    result = calculate_driver_pay(load_pay, percentage)
    assert result == expected
```

#### 4.9.2 Use coverage tools for test coverage

Monitor test coverage to ensure comprehensive testing:

```bash
# Install coverage
pip install coverage

# Run tests with coverage
coverage run --source='.' manage.py test
coverage report
coverage html  # Generate HTML report
```

#### 4.9.3 Use setUpClass for expensive operations

For expensive setup operations that can be shared across test methods:

```python
from core.test import APITestCase

class TestOrderCalculations(APITestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Expensive operations here
        cls.complex_data = generate_complex_test_data()

    def test_calculation_1(self):
        # Use self.complex_data
        pass
```

### 4.10 Fixture Best Practices

#### 4.10.1 Use correct model names in fixtures

Bad example:

```json
[
  {
    "model": "order.orderstop",
    "pk": 1,
    "fields": {}
  }
]
```

Good example:

```json
[
  {
    "model": "order.OrderStop",
    "pk": 1,
    "fields": {}
  }
]
```

#### 4.10.2 Separate fixtures by model type

Keep different models in separate fixture files for better organization:

Bad example:

```json
# fixtures/mixed_models.json
[
  {
    "model": "order.Order",
    "pk": 1,
    "fields": {
      "customer": 1,
      "mc_number": 1
    }
  },
  {
    "model": "order.Trip",
    "pk": 1,
    "fields": {
      "order": 1,
      "pickup": 1,
      "delivery": 2
    }
  }
]
```

Good example:

```json
# fixtures/order.json
[
  {
    "model": "order.Order",
    "pk": 1,
    "fields": {
      "customer": 1,
      "mc_number": 1
    }
  }
]

# fixtures/trip.json
[
  {
    "model": "order.Trip",
    "pk": 1,
    "fields": {
      "order": 1,
      "pickup": 1,
      "delivery": 2
    }
  }
]
```

#### 4.10.3 Keep only one object per file in shared fixtures

For shared fixtures that are reused across multiple tests, keep only one JSON object per file. This makes fixtures more maintainable and prevents unintended side effects.

**Why?**
- Easier to understand what data is being loaded
- Prevents accidental dependencies between tests
- Makes it clear which object is being used
- Simplifies fixture management and updates

Bad example (multiple objects in shared fixture):

```json
# fixtures/shared/user.json
[
  {
    "model": "auth.User",
    "pk": 1,
    "fields": {
      "username": "admin",
      "email": "admin@example.com"
    }
  },
  {
    "model": "auth.User",
    "pk": 2,
    "fields": {
      "username": "support",
      "email": "support@example.com"
    }
  },
  {
    "model": "auth.User",
    "pk": 3,
    "fields": {
      "username": "dispatcher",
      "email": "dispatcher@example.com"
    }
  }
]
```

Good example (one object per file):

```json
# fixtures/shared/user_admin.json
[
  {
    "model": "auth.User",
    "pk": 1,
    "fields": {
      "username": "admin",
      "email": "admin@example.com"
    }
  }
]

# fixtures/shared/user_support.json
[
  {
    "model": "auth.User",
    "pk": 2,
    "fields": {
      "username": "support",
      "email": "support@example.com"
    }
  }
]

# fixtures/shared/user_dispatcher.json
[
  {
    "model": "auth.User",
    "pk": 3,
    "fields": {
      "username": "dispatcher",
      "email": "dispatcher@example.com"
    }
  }
]
```

**Usage in tests:**

```python
class TestOrderCreate(APITestCase):
    fixtures = [
        "apps/customer/tests/fixtures/shared/user_admin.json",
        "apps/customer/tests/fixtures/shared/mc_number.json",
    ]

    def test_creates_order(self):
        # Clear which user is being used (pk=1 from user_admin.json)
        user = User.objects.get(pk=1)
        assert user.username == "admin"
```

**Note:** For test-specific fixtures, you can have multiple objects in one file if they are only used together in specific test scenarios.


### 4.11 Test Assertions and Validation

#### 4.11.1 Use multiple specific assertions

**Always use as many assertions as needed** - don't limit yourself to one assertion per test.

Bad example (too few assertions):

```python
@pytest.mark.django_db
def test_creates_order():
    order = create_order(pickup_address="Tashkent", delivery_address="Samarkand")
    assert order.id is not None  # Bad: Only checks ID
```

Good example (comprehensive assertions):

```python
@pytest.mark.django_db
def test_creates_order():
    """Test order creation with all fields"""
    customer = baker.make(Customer, status=Customer.Status.ACTIVE)
    order = create_order(
        customer_id=customer.id,
        pickup_address="Tashkent, Chilonzor",
        delivery_address="Samarkand, Center",
        cargo_description="Electronics",
        weight_kg=Decimal('25.5')
    )

    # Good: Multiple assertions - verify everything
    assert order.id is not None
    assert order.customer == customer
    assert order.pickup_address == "Tashkent, Chilonzor"
    assert order.delivery_address == "Samarkand, Center"
    assert order.cargo_description == "Electronics"
    assert order.weight_kg == Decimal('25.5')
    assert order.status == Order.Status.PENDING
    assert order.created_at is not None
    assert order.updated_at is not None
```

#### 4.11.2 Use direct values in assertions

Bad example:

```python
assert order.status == data["status"]
assert order.pickup_address == data["pickup_address"]
```

Good example:

```python
assert order.status == Order.Status.PENDING
assert order.pickup_address == "Tashkent, Chilonzor"
assert order.is_express is False
```

#### 4.11.3 Use pytest-snapshot for complex structures

For complex dictionaries, lists, or API responses, use snapshot testing:

```python
# Install
pip install pytest-snapshot model-bakery

# Use in tests
import pytest

@pytest.mark.django_db
def test_order_api_response(api_client, snapshot):
    """Test full API response structure"""
    customer = baker.make(Customer, status=Customer.Status.ACTIVE)
    order = baker.make(
        Order,
        customer=customer,
        pickup_address="Tashkent, Chilonzor",
        delivery_address="Samarkand, Center",
        status=Order.Status.PENDING
    )

    response = api_client.get(f"/api/v1/orders/{order.id}/")

    # Snapshot saves the response structure
    # On first run, creates snapshot file
    # On subsequent runs, compares against snapshot
    snapshot.assert_match(response.json())

@pytest.mark.django_db
def test_order_list_structure(api_client, snapshot):
    """Test list response structure"""
    customer = baker.make(Customer, status=Customer.Status.ACTIVE)
    baker.make(Order, customer=customer, _quantity=3)

    response = api_client.get("/api/v1/orders/")

    # Verify structure matches snapshot
    snapshot.assert_match(response.json())
```

**When to use snapshots:**
- Complex API responses
- Large data structures
- Serializer output

**When NOT to use snapshots:**
- Simple values (use regular assertions)
- Frequently changing data


### 4.12 Mocking External Services

#### 4.12.1 Use descriptive mock parameter names

Bad example:

```python
class TestCancelOrder(APITestCase):
    @mock.patch.object(SuperDispatchClient, "cancel_paid_order")
    def test_cancels_order(self, mock_cancel: Mock):
        pass
```

Good example:

```python
class TestCancelOrder(APITestCase):
    @mock.patch.object(SuperDispatchClient, "cancel_paid_order")
    def test_cancels_order(self, mock_cancel_paid_order: Mock):
        pass
```

#### 4.12.2 Mock only external calls, not internal functions

Integration tests should only patch third-party calls, not internal application code.

Bad example:

```python
class TestCancelOrder(APITestCase):
    @mock.patch("order.services.notify_customer")  # Internal function - avoid
    def test_cancels_order(self, mock_notify_customer: Mock):
        response = self.client.post("/api/v1/orders/1/cancel/")
        mock_notify_customer.assert_called_once()
```

Good example:

```python
class TestCancelOrder(APITestCase):
    @mock.patch.object(EmailClient, "send")  # External service - good
    def test_cancels_order(self, mock_send: Mock):
        response = self.client.post("/api/v1/orders/1/cancel/")
        mock_send.assert_called_once()
```

#### 4.12.3 Another great tool for mocking pytest-mock

`pytest-mock` provides cleaner mocking syntax via the `mocker` fixture:

```python
# Install
pip install pytest-mock

# Use in tests
import pytest
from order.services import send_order_notification

@pytest.mark.django_db
def test_sends_order_notification(mocker):
    """Test order notification sending with pytest-mock"""
    # Mock external SMS API
    mock_sms_send = mocker.patch("requests.post")
    mock_sms_send.return_value.status_code = 200
    mock_sms_send.return_value.json.return_value = {"success": True}

    # Call service
    result = send_order_notification(
        phone="+998901234567",
        message="Your order has been created"
    )

    # Verify
    assert result is True
    mock_sms_send.assert_called_once()
    call_args = mock_sms_send.call_args
    assert "+998901234567" in str(call_args)

@pytest.mark.django_db
def test_handles_sms_api_failure(mocker):
    """Test SMS API failure handling"""
    mock_sms_send = mocker.patch("requests.post")
    mock_sms_send.side_effect = requests.RequestException("API Error")

    with pytest.raises(SMSServiceError):
        send_sms_notification(phone="+998901234567", message="Test")
```

#### 4.12.4 Use mocker.spy() for partial mocking

When you want to call the real function but verify it was called:

```python
@pytest.mark.django_db
def test_logs_order_creation(mocker):
    """Test that order creation is logged"""
    # Spy on logger - calls real function but tracks calls
    spy_logger = mocker.spy(logger, "info")

    customer = baker.make(Customer, status=Customer.Status.ACTIVE)
    order = baker.make(Order, customer=customer, pickup_address="Tashkent")

    # Verify logger was called
    spy_logger.assert_called()
    assert "Tashkent" in str(spy_logger.call_args)
```

### 4.13 Common Testing Patterns

#### 4.13.1 Test error cases explicitly

Always test both success and failure scenarios:

```python
class TestCreateOrder(APITestCase):
    def test_creates_order_successfully(self):
        """Test successful order creation"""
        data = {"customer": {"id": 1}, "mc_number": {"id": 1}}
        response = self.client.post("/api/v1/orders/", data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_returns_400_when_customer_is_missing(self):
        """Test order creation fails without customer"""
        data = {"mc_number": {"id": 1}}
        response = self.client.post("/api/v1/orders/", data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("customer", response.json()["errors"])
```

#### 4.13.2 Use helper methods for common operations

Create helper methods to reduce code duplication:

```python
class TestOrderOperations(APITestCase):
    def _create_order(self, **kwargs):
        """Helper method to create order with default values"""
        defaults = {"customer_id": 1, "mc_number_id": 1, "status": Order.Status.BOOKED}
        defaults.update(kwargs)
        return Order.objects.create(**defaults)

    def test_cancels_order(self):
        order = self._create_order(status=Order.Status.BOOKED)
        response = self.client.post(f"/api/v1/orders/{order.id}/cancel/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
```

### 4.14 Testing External API Integrations

#### 4.14.1 Use VCR.py for recording HTTP interactions

VCR.py records HTTP interactions and replays them in tests - perfect for testing external APIs:

```python
# Install
pip install vcrpy pytest-vcr

# Use in tests
import pytest
import vcr
from integrations.sdks.superdispatch import SuperDispatchSDK
from integrations.sdks.superdispatch.exceptions import SuperDispatchAPIError
from integrations.samsara import SamsaraSDK
from mc.models import McNumber

@pytest.mark.django_db
@vcr.use_cassette('fixtures/vcr_cassettes/superdispatch_get_order.yaml')
def test_fetches_order_from_superdispatch():
    """Test SuperDispatch API integration - fetch order details"""
    # First run: Makes real API call and records to cassette
    # Subsequent runs: Replays from cassette (no real API call)

    mc_number = McNumber.objects.get(id=1)
    client = SuperDispatchSDK(mc_number=mc_number)

    result = client.get_order(order_id="SD123456")

    assert result["id"] == "SD123456"
    assert result["status"] == "dispatched"
    assert result["pickup"]["city"] == "Los Angeles"
    assert result["delivery"]["city"] == "New York"

# With pytest-vcr
@pytest.mark.django_db
@pytest.mark.vcr
def test_fetches_vehicle_locations_from_samsara():
    """Test Samsara API integration - fetch vehicle locations"""
    client = SamsaraSDK(api_key="test_api_key")

    locations = client.list_vehicle_locations()

    assert len(locations) > 0
    assert "latitude" in locations[0]
    assert "longitude" in locations[0]
    assert "vehicle_id" in locations[0]

# Custom VCR configuration
@pytest.mark.django_db
@vcr.use_cassette(
    'fixtures/vcr_cassettes/superdispatch_error.yaml',
    filter_headers=['authorization'],  # Don't record auth tokens
    record_mode='once'  # Record once, then replay
)
def test_handles_superdispatch_api_error():
    """Test SuperDispatch API error handling"""
    mc_number = McNumber.objects.get(id=1)
    client = SuperDispatchSDK(mc_number=mc_number)

    with pytest.raises(SuperDispatchAPIError):
        client.get_order(order_id="invalid_order_id")
```

**VCR.py Benefits:**
- No need to mock complex API responses
- Tests work offline after first run
- Fast test execution (no real API calls)
- Catches API changes (response structure)
- Real integration testing

**VCR.py Configuration:**

```python
# conftest.py
import pytest

@pytest.fixture(scope="module")
def vcr_config():
    return {
        "filter_headers": ["authorization", "api-key"],
        "record_mode": "once",
        "match_on": ["uri", "method"],
        "cassette_library_dir": "fixtures/vcr_cassettes",
    }
```

## Test folder structure

Tests are organised by their type:

- `tests/unit/` - Isolated unit tests that test the behaviour of a single unit.
  Collaborators should be mocked. No database or network access is permitted.

- `tests/integration/` - For testing several units and how they are plumbed
  together. These often require database access and use factories for set-up.
  These are best avoided in favour or isolated unit tests (to drive design) and
  end-to-end functional tests (to help us sleep better at night knowing things
  work as expected).

- `tests/functional/` - For end-to-end tests designed to check everything is
  plumbed together correctly. These should use webtest or Django's
  `call_command` function to trigger the test and only patch third party calls.

## Test module names for unit and integration tests

The file path of a unit (or integration) test module should mirror the structure
of the application module it's testing.

E.g. `sabhaya_parivar/path/to/something.py` should have tests in
`tests/unit/path/to/test_something.py`.

## Test module names for functional tests

The file path of a functional test module should adopt the same naming as the
_use-case_ it is testing. Don't mirror the name of an application module.

E.g. The "direct registration" journey should have functional tests in somewhere
like `tests/functional/consumersite/test_direct_registration.py`.

## Test class structure

For each object being tested, use a test class to group its tests. E.g:

```python
from somewhere import some_function


class TestSomeFunction:
    def test_does_something_in_a_certain_way(self):
        ...

    def test_does_something_in_a_different_way(self):
        ...
```

Name the test methods so that they complete a sentence started by the test class
name. This is done in the above example to give:

- "test `some_function` does something in a certain way"
- "test `some_function` does something in a different way"

Using this technique, ensure the names accurately describe what the test is
testing.

This is less important for functional tests which don't call into a single
object's API.

## Isolation

Don't assume that tests that use the database are fully isolated from each
other. Your tests should not make assertions about the global state of the
database.

For example, a test should not assert that there are only a certain number of
model instances in the database, as a transactional test (which does commit to
the same DB) running concurrently may have created some.

### Why aren't they isolated?

While in most cases tests _are_ isolated (i.e. they run in separate database
transactions), a few of our tests use the Pytest marker `transaction=true`. This
causes them to use `TransactionTestCase`, which, confusingly, doesn't run in a
transaction. Because we run our tests concurrently (using the `--numprocesses`
flag), these non-wrapped transactions are not isolated from other tests running
at the same time.

## Freeze or inject time for tests

Don't let tests or the system-under-test call the system clock unless it is
being explicitly controlled using a tool like
[freezegun](https://github.com/spulec/freezegun).

This guards against a whole class of date-related test bugs which often manifest
themselves if your test-suite runs in the hours before or after midnight.
Typically these are caused by DST offsets where a datetime in UTC has a
different date to one in the local timezone.

For unit tests, it's best to design functions and classes to have
dates/datetimes injected so freezegun isn't necessary.

For integration or functional tests, wrap the fixture creation and test
invocation in the freezegun decorator/context-manager to give tight control of
what the system clock calls will return.

Use this technique to control the context/environment in which a test executes
so that it behaves predictably whatever time of day the test suite is run. Don't
always pick a "safe" time for a test to run; use this technique to test
behaviour at trickier times such as midnight on DST offset dates.

## Unit test method structure

A unit test has three steps:

- GIVEN: put the world in the right state for the test
- WHEN: call the unit under test (and possibly capture its output)
- THEN: check that the right output was returned (or the right calls to
  collaborators were made).

To aid readability, organise your test methods in this way, adding a blank line
between each step. Trivial example:

```python
class TestSomeFunction:
    def test_does_something_in_a_certain_way(self):
        # GIVEN
        input = {"a": 100}

        # WHEN
        output = some_function(input)

        # THEN
        assert output == 300
```

This applies less to functional tests which can make many calls to the system.

## Functional test method structure

For functional tests, use comments and blank lines to ensure each step of the
test is easily understandable. E.g:

```python
def test_some_longwinded_process(support_client, factory):
    # Create an electricity-only account with one agreement
    account = factory.create_electricity_only_account()
    product = factory.create_green_product()
    agreement = factory.ElectricityAgreement(tariff__product=product, account=account)

    # Load account detail page and check the agreement is shown
    response = support_client.get("account", number=account.number)
    response.assert_status_ok()

    # Fill in form to revoke agreement
    ...

    # Check agreement has been revoked
    ...
```

You get the idea.

## Don't use numbered variables

Avoid numbering variables like so:

```py
def test_something(factory):
    account1 = factory.Account()
    account2 = factory.Account()
    ...
```

There's _always_ a better naming that avoids numeric suffixes and more clearly
expresses intent.

For instance, if you need more than one of something and it's not important to
distinguish between each instance, just use an iterable:

```py
def test_something(factory):
    accounts = [factory.Account(), factory.Account()]
    ...
    # some action happens to the accounts
    ...
    for account in accounts:
        assert account.action_happened  # some assertion on each item in iterable
```

If you do need to distinguish between the instances later on, then use the
distinguishing features to guide the naming of each variable. For example:

```py
def test_something(factory):
    withdrawn_account = factory.Account(status="WITHDRAWN")
    active_account = factory.Account(status="ACTIVE")
    accounts = [withdrawn_account, active_account]
    ...
    # some action happens to the accounts
    ...
    assert active_account.action_happened
```
