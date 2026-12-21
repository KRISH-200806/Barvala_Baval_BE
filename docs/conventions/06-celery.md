# Celery and events conventions

- Date: 2025-11-26
- Author(s): [Mukhammad Karimov](@heykarimoff), [Ibrohim Ermatov](@Ibrohimbek)
- Status: `Active`

## Table of Contents

- [Publishing events](#publishing-events)
- [Celery tasks](#celery-tasks)
- [Celery Background Tasks](#celery-background-tasks)

## Publishing events

When publishing application events, the `params` should be things that are known
_before_ the event, while `meta` should be things known _after_ the event as
well as general contextual fields that aren't directly related to the event
itself (like a request user-agent).

Example:

```python
result = do_something(foo, bar)

events.publish(
    event=events.types.SOMETHING_WAS_DONE,
    params={
        "foo": foo,
        "bar": bar,
    },
    meta={"result": result},
)
```

Prefer passing IDs of model instances rather than the instances of themselves.
E.g. prefer `params={'bill_id': bill.id}` to `params={'bill': bill}`.

Also, call `.isoformat()` on any dates or datetimes as that gives a more useful
string.

Prefer using the
[reverse domain name notation](https://en.wikipedia.org/wiki/Reverse_domain_name_notation)
naming convention for event type constants. This can aid performing queries in
our logging platform.

Example:

```python
COMMS_MESSAGE_SEND_SUCCESS = "comms.message.send-success"
COMMS_MESSAGE_SEND_ERROR = "comms.message.send-error"
```

Which then makes it easy to perform these three such queries.

```json
# Only successful send message events
json.event:"comms.message.send-success"

# Only error send message events
json.event:"comms.message.send-error"

# All send message events (i.e. both success and error)
json.event:"comms.message.send-*"
```

## Celery tasks

Care is required when changing Celery task signatures as publishers and
consumers get deployed at different times. It's important that changes to how an
event is published don't cause consumers to crash.

To protect against this, Celery tasks should be defined like this:

```python
@app.task(queue=settings.MY_QUEUE)
def my_task(*, foo, bar, **kwargs):
    ...
```

and called like this:

```python
my_task.apply_async(kwargs={"foo": 1, "bar": 2})
```

Things to note:

1. The task is declared with a specific queue. It's easier to troubleshoot queue
   issues if tasks are categorised like this. Note that the queue is specified
   when we declare the task, not when we trigger the task, as we want each
   specific task to be added to the same queue.
2. The task is called using `kwargs`, not `args` - and the task declaration uses
   a leading `*` to enforce this.
3. The task signature ends with `**kwargs` to capture any additional arguments.
   This simplifies the future addition of arguments, as older workers can still
   handle newer tasks without crashing.

These steps provide some robustness to signature changes but they are not
watertight.

For frequently called tasks (that may be in-flight during a deployment), a
two-phase approach is required (similar to how backwards-incompatible database
migrations are handled).

First the consumer function needs to be updated to handle both the old and new
way of calling it (this may be to return new payloads to the queue if they can't
be handled). This then needs to be deployed.

Second, the publisher and consumer can be modified to use the new calling
args/kwargs. When this deploys, the older consumers should handle any published
events gracefully before they are terminated.

## Celery Background Tasks

Celery is used for asynchronous task processing (sending emails, SMS, generating reports, etc.).

### Task Naming and Organization

Task file structure example:

```
registry/
├── tasks/
│   ├── __init__.py
│   ├── notifications.py      # SMS, email tasks
│   ├── reports.py            # Report generation tasks
│   └── sync.py               # Data synchronization tasks
```

Use `verb_noun` format for task names:

```python
# registry/tasks/notifications.py
from celery import shared_task

# Good - descriptive verb_noun format
@shared_task
def send_sms_notification(phone: str, message: str):
    """Send SMS notification to driver."""
    pass

@shared_task
def send_email_notification(email: str, subject: str, body: str):
    """Send email notification."""
    pass

# Bad - unclear names
@shared_task
def notify(data):
    pass

@shared_task
def task1(params):
    pass
```

### Task Best Practices

Use explicit parameters, not **kwargs.

```python
# Bad - unclear signature
@shared_task
def send_notification(**kwargs):
    phone = kwargs.get("phone")
    message = kwargs.get("message")
    # ...

# Good - explicit parameters with type hints
@shared_task
def send_sms_notification(phone: str, message: str, driver_id: int | None = None):
    """Send SMS notification.

    Args:
        phone: Phone number in format +1XXXXXXXXXX
        message: SMS message text
        driver_id: Optional driver ID for logging
    """
    # ...
```

### Keep tasks idempotent

Tasks should be safe to retry - running the same task multiple times should have the same effect as running it once.

```python
# Good - idempotent task
@shared_task
def update_driver_status(driver_id: int, status: str):
    """Update driver status - safe to retry."""
    driver = Driver.objects.get(id=driver_id)
    driver.status = status
    driver.save(update_fields=['status'])

# Bad - not idempotent
@shared_task
def increment_trip_count(driver_id: int):
    """Increment trip count - NOT safe to retry!"""
    driver = Driver.objects.get(id=driver_id)
    driver.trip_count += 1  # Will increment multiple times on retry
    driver.save()
```

### Use task retry with exponential backoff

```python
from celery import shared_task
from celery.exceptions import MaxRetriesExceededError
import requests

@shared_task(
    bind=True,
    max_retries=3,
    default_retry_delay=60  # 1 minute
)
def sync_order_to_superdispatch(self, order_id: int, data: dict):
    """Sync order to SuperDispatch with retry logic."""
    try:
        response = requests.post(
            "https://carrier.superdispatch.com/v1/orders",
            json=data,
            timeout=10
        )
        response.raise_for_status()
        return response.json()

    except (requests.RequestException, requests.Timeout) as exc:
        # Retry with exponential backoff: 1min, 2min, 4min
        try:
            raise self.retry(exc=exc, countdown=2 ** self.request.retries * 60)
        except MaxRetriesExceededError:
            # Log error and notify admin
            logger.error(f"Failed to sync order to SuperDispatch after 3 retries: {exc}")
            raise
```

### Pass IDs, not model instances

```python
# Bad - passing model instance
@shared_task
def send_welcome_email(driver):
    send_email(driver.email, "Welcome!")

# Good - passing ID
@shared_task
def send_welcome_email(driver_id: int):
    """Send welcome email to driver."""
    driver = Driver.objects.get(id=driver_id)
    send_email(driver.email, "Welcome!")

# Usage in view/service
driver = create_driver(...)
send_welcome_email.delay(driver.id)  # Pass ID, not instance
```

**Why?** Model instances can't be serialized to JSON for Celery queue.

### Task Scheduling with Celery Beat

Define periodic tasks in settings.

```python
# core/settings/base.py
from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    'send-birthday-notifications': {
        'task': 'registry.tasks.notifications.send_birthday_notifications',
        'schedule': crontab(hour=9, minute=0),  # Every day at 9:00 AM
    },
    'cleanup-old-logs': {
        'task': 'order.tasks.maintenance.cleanup_old_logs',
        'schedule': crontab(hour=2, minute=0, day_of_week=1),  # Every Monday at 2:00 AM
    },
    'sync-with-superdispatch': {
        'task': 'order.tasks.sync.sync_with_superdispatch',
        'schedule': 3600.0,  # Every hour (in seconds)
    },
}
```

### Periodic task examples

```python
# order/tasks/notifications.py
from celery import shared_task
from datetime import date
from driver.models import Driver

@shared_task
def send_birthday_notifications():
    """Send birthday SMS to drivers - runs daily at 9:00 AM."""
    today = date.today()
    drivers = Driver.objects.filter(
        birth_date__day=today.day,
        birth_date__month=today.month,
        status=Driver.Status.ACTIVE
    ).exclude(phone__isnull=True)

    for driver in drivers:
        send_sms_notification.delay(
            phone=driver.phone,
            message=f"Happy Birthday, {driver.first_name}!",
            driver_id=driver.id
        )

    return f"Sent birthday notifications to {drivers.count()} drivers"

# order/tasks/maintenance.py
@shared_task
def cleanup_old_logs():
    """Delete logs older than 30 days - runs weekly."""
    from django.utils import timezone
    from datetime import timedelta
    from integrations.models import IntegrationLog

    cutoff_date = timezone.now() - timedelta(days=30)
    deleted_count = IntegrationLog.objects.filter(
        created_datetime__lt=cutoff_date
    ).delete()[0]

    return f"Deleted {deleted_count} old log entries"
```

### Task Monitoring and Logging

Add logging to tasks for monitoring and debugging.

```python
import logging
from celery import shared_task

logger = logging.getLogger(__name__)

@shared_task
def send_sms_notification(phone: str, message: str, driver_id: int | None = None):
    """Send SMS notification with logging."""
    logger.info(f"Sending SMS to {phone}, driver_id={driver_id}")

    try:
        result = sms_service.send(phone, message)
        logger.info(f"SMS sent successfully to {phone}, message_id={result['id']}")
        return result

    except Exception as exc:
        logger.error(f"Failed to send SMS to {phone}: {exc}", exc_info=True)
        raise
```

### Track task execution

```python
@shared_task(bind=True)
def generate_monthly_report(self, month: int, year: int):
    """Generate monthly report with progress tracking."""
    total_steps = 5

    # Update task state
    self.update_state(
        state='PROGRESS',
        meta={'current': 1, 'total': total_steps, 'status': 'Collecting data...'}
    )

    # Step 1: Collect data
    data = collect_report_data(month, year)

    self.update_state(
        state='PROGRESS',
        meta={'current': 2, 'total': total_steps, 'status': 'Processing...'}
    )

    # Step 2: Process data
    processed = process_data(data)

    # ... more steps

    return {'status': 'completed', 'file_url': report_url}
```

### Testing Celery Tasks

Test tasks synchronously by calling them directly. Mock external services.

```python
import pytest
from registry.tasks.notifications import send_sms_notification

@pytest.mark.django_db
def test_sends_sms_notification(mocker):
    """Test SMS notification task."""
    # Mock external SMS service
    mock_sms = mocker.patch("registry.tasks.notifications.sms_service.send")
    mock_sms.return_value = {"id": "123", "status": "sent"}

    # Call task directly (synchronously)
    result = send_sms_notification(
        phone="+12345678901",
        message="Test message",
        driver_id=1
    )

    # Verify
    assert result["status"] == "sent"
    mock_sms.assert_called_once_with("+12345678901", "Test message")

@pytest.mark.django_db
def test_birthday_notifications_task(mocker):
    """Test birthday notifications periodic task."""
    from datetime import date
    from model_bakery import baker
    from driver.models import Driver

    # Create test data
    today = date.today()
    driver = baker.make(
        Driver,
        birth_date=date(2000, today.month, today.day),
        status=Driver.Status.ACTIVE,
        phone="+12345678901"
    )

    # Mock send task
    mock_send = mocker.patch("order.tasks.notifications.send_sms_notification.delay")

    # Run task
    from order.tasks.notifications import send_birthday_notifications
    result = send_birthday_notifications()

    # Verify
    assert "1 drivers" in result
    mock_send.assert_called_once()
```

### Common Celery Patterns

Chain tasks (sequence execution):

```python
from celery import chain

# Execute tasks in sequence
result = chain(
    process_data.s(data_id),
    generate_report.s(),
    send_email_with_report.s(email="admin@example.com")
).apply_async()
```

Group tasks (parallel execution):

```python
from celery import group

# Execute tasks in parallel
job = group(
    send_sms_notification.s(phone="+998901234567", message="Test 1"),
    send_sms_notification.s(phone="+998901234568", message="Test 2"),
    send_sms_notification.s(phone="+998901234569", message="Test 3"),
)
result = job.apply_async()
```

Chord (group + callback):

```python
from celery import chord

# Run tasks in parallel, then run callback with results
callback = send_summary_email.s(email="admin@example.com")
header = group(
    process_order.s(order_id=1),
    process_order.s(order_id=2),
    process_order.s(order_id=3),
)
result = chord(header)(callback)
```

### Celery Configuration Best Practices

```python
# core/settings/base.py

# Celery Configuration
CELERY_BROKER_URL = env("CELERY_BROKER_URL", default="redis://localhost:6379/0")
CELERY_RESULT_BACKEND = env("CELERY_RESULT_BACKEND", default="redis://localhost:6379/0")

# Task serialization
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_ACCEPT_CONTENT = ['json']

# Timezone
CELERY_TIMEZONE = 'Asia/Tashkent'
CELERY_ENABLE_UTC = True

# Task time limits
CELERY_TASK_TIME_LIMIT = 30 * 60  # 30 minutes hard limit
CELERY_TASK_SOFT_TIME_LIMIT = 25 * 60  # 25 minutes soft limit

# Task result expiration
CELERY_RESULT_EXPIRES = 3600  # 1 hour

# Task routing
CELERY_TASK_ROUTES = {
    'registry.tasks.notifications.*': {'queue': 'notifications'},
    'registry.tasks.reports.*': {'queue': 'reports'},
    'registry.tasks.sync.*': {'queue': 'sync'},
}
```

### Quick Reference

**Task Naming:**

- Use `verb_noun` format: `send_sms_notification`, `generate_report`
- Use explicit parameters with type hints
- Don't use `**kwargs` or unclear names

**Task Design:**

- Keep tasks idempotent (safe to retry)
- Pass IDs, not model instances
- Use retry with exponential backoff
- Add logging for monitoring

**Periodic Tasks:**

- Define in `CELERY_BEAT_SCHEDULE`
- Use `crontab` for scheduled tasks
- Keep tasks lightweight

**Testing:**

- Call tasks directly (synchronously) in tests
- Mock external services
- Test both success and failure scenarios
