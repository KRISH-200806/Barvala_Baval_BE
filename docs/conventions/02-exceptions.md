# Exception handling

- Date: 2025-11-26
- Author(s): [Mukhammad Karimov](@heykarimoff), [Ibrohim Ermatov](@Ibrohimbek)
- Status: `Active`

## Table of Contents

- [Error Handling and Validation](#error-handling-and-validation)
- [Catching exceptions](#catching-exceptions)
- [Don't do nothing silently](#dont-do-nothing-silently)
- [Logging exceptions](#logging-exceptions)
- [Distinguish between anticipated and unanticipated exceptions](#distinguish-between-anticipated-and-unanticipated-exceptions)
- [Exception imports](#exception-imports)

## Error Handling and Validation

### Use custom exceptions for business logic errors

Define custom exceptions in a dedicated `exceptions.py` file within each app.

Bad example:

```python
# services.py
def create_order(customer_id, **kwargs):
    if not Customer.objects.filter(id=customer_id).exists():
        raise ValueError("Customer not found")  # Generic exception
```

Good example:

```python
# exceptions.py
class CustomerNotFoundError(Exception):
    pass

# services.py
from .exceptions import CustomerNotFoundError

def create_order(customer_id, **kwargs):
    if not Customer.objects.filter(id=customer_id).exists():
        raise CustomerNotFoundError(f"Customer with id {customer_id} not found")
```

### Handle exceptions in views, not services

Services should raise exceptions, views should catch and convert them to appropriate HTTP responses.

Bad example:

```python
# services.py
from rest_framework.exceptions import ValidationError

def create_order(customer_id, **kwargs):
    if not Customer.objects.filter(id=customer_id).exists():
        raise ValidationError("Customer not found")  # HTTP concern in service
```

Good example:

```python
# services.py
from .exceptions import CustomerNotFoundError

def create_order(customer_id, **kwargs):
    if not Customer.objects.filter(id=customer_id).exists():
        raise CustomerNotFoundError(f"Customer {customer_id} not found")

# views.py
from rest_framework.exceptions import ValidationError
from ..exceptions import CustomerNotFoundError

class CreateOrderView(APIView):
    def post(self, request):
        try:
            order = create_order(**data)
        except CustomerNotFoundError as e:
            raise ValidationError({"customer": str(e)})
```

### Logging and Error Monitoring

#### Use KeyValueFormatter with extra dict

The project uses `KeyValueFormatter` which automatically appends `extra={}` dict items as key-value pairs to logs.

```python
import logging

logger = logging.getLogger(__name__)

def create_trip_expense(trip_id: int, quantity: Decimal, rate: Decimal):
    logger.info(
        f"Creating trip expense for trip {trip_id}",
        extra={
            "trip_id": trip_id,
            "quantity": str(quantity),
            "rate": str(rate)
        }
    )
```

#### Logging levels

- `DEBUG`: Detailed information for diagnosing problems (not logged in production)
- `INFO`: General informational messages (business events, successful operations)
- `WARNING`: Expected errors that don't require immediate action (validation failures, retries)
- `ERROR`: Unexpected errors that need investigation (500 errors, external API failures)
- `CRITICAL`: System-level failures requiring immediate attention

#### Sentry integration - what to send and what not to send

**SEND to Sentry (unexpected errors):**

- Unhandled exceptions (500 errors)
- Database connection failures
- External API failures after retries
- Data corruption/integrity issues
- Performance degradation (slow queries > 5s)

**DON'T send to Sentry (expected errors):**

- Validation errors (400 errors)
- Authentication failures (401)
- Permission denied (403)
- Not found (404)
- Business logic errors (e.g., insufficient balance)

```python
import sentry_sdk
from sentry_sdk import capture_exception

def process_payment(order_id: int, amount: Decimal):
    try:
        response = stripe_client.charge(amount)
    except StripeValidationError as e:
        # Expected error - don't send to Sentry
        logger.info(
            f"Payment validation failed for order {order_id}",
            extra={"order_id": order_id, "error": str(e)}
        )
        raise

    except StripeAPIError as e:
        # Unexpected error - send to Sentry with context
        with sentry_sdk.push_scope() as scope:
            scope.set_context("payment", {
                "order_id": order_id,
                "amount": str(amount),
                "error_code": e.code
            })
            scope.set_tag("payment_provider", "stripe")
            capture_exception(e)

        logger.error(
            f"Stripe API failed for order {order_id}",
            extra={"order_id": order_id, "error_code": e.code},
            exc_info=True
        )
        raise
```

## Catching exceptions

Don't use bare `except:` clauses; always specify the exception types that should
be caught.

Don't catch
[`BaseException`](https://docs.python.org/3.10/library/exceptions.html#BaseException)
(as this can block keyboard interrupts and system exits).

Further, only catch the
[`Exception`](https://docs.python.org/3.10/library/exceptions.html#Exception)
type in these cases:

1. **If you are re-raising the exception.** This is appropriate when you want to
   log the exception (to Sentry normally) but allow somewhere further up the
   call chain to handle it.

   ```py
   def do_the_thing():
       try:
           do_the_subthing()
       except Exception:
           # This is unexpected so let's log to Sentry.
           logger.exception("Unable to do the subthing")

           # Re-raise the exception so somewhere higher up in the call chain can
           # handle it.
           raise
   ```

1. **If you are re-raising a different exception.** This is appropriate if you
   want to ensure all errors from some component are converted into an
   `UnableTo`-style domain exception so callers don't have to worry about other
   types. Since we have a convention to distinguish between anticipated and
   unanticipated exceptions, this would normally indicate
   something unanticipated has happened in your component and should be logged
   to Sentry for further investigation.

   ```py
   def do_the_thing():
       try:
           do_the_subthing()
       except Exception as e:
           # This is unexpected so let's log to Sentry.
           logger.exception("Unable to do the subthing")

           # Convert into a specific exception so callers of this function don't
           # have to worry about catching Exception.
           raise UnableToDoTheThing(...) from e
   ```

   Remember to chain the exceptions (using `raise ... from ...`) so it's clear
   the one exception lead to the other. This can be thought of as an "isolation
   point".

1. **If you want to provide a better experience for the end user than the
   default exception handler.** E.g. it often makes sense to catch `Exception`
   in HTTP views so you can show a more meaningful error to the end user (than
   "Internal server error"). When doing this, the exception should always be
   logged to Sentry for further investigation. E.g

   ```py
   class MyView(generic.FormView):
       def form_valid(self, form):
           try:
               usecase.perform_action()
           except Exception:
               # This is unanticipated so let's log to Sentry...
               logger.exception("Unable to perform action")

               # ...and show a friendly message to the end user.
               msg = (
                   "Something went wrong when processing your submission. "
                   "We're going to look into it."
               )
               form.add_error(None, msg)
               return self.form_invalid(form)
   ```

## Don't do nothing silently

Avoid this pattern:

```python
def do_something(*args, **kwargs):
    if thing_done_already():
        return
    if preconditions_not_met():
        return
    ...
```

where the function makes some defensive checks and returns without doing
anything if these fail. From the caller's point of view, it can't tell whether
the action was successful or not. This leads to subtle bugs.

It's much better to be explicit and use exceptions to indicate that an action
couldn't be taken. E.g.:

```python
def do_something(*args, **kwargs):
    if thing_done_already():
        raise ThingAlreadyDone
    if thing_not_ready():
        raise ThingNotReady
    ...
```

Let the calling code decide how to handle cases where the action has already
happened or the pre-conditions aren't met. The calling code is usually in the
best place to decide if doing nothing is the right action.

If it _really_ doesn't matter if the action succeeds or fails from the caller's
point-of-view (a "fire-and-forget" action), then use a wrapper function that
delegates to the main function but swallows all exceptions:

```python
def do_something(*args, **kwargs):
    try:
        _do_something(*args, **kwargs)
    except (ThingsAlreadyDone, ThingNotReady):
        # Ignore these cases
        pass


def _do_something(*args, **kwargs):
    if thing_done_already():
        raise ThingAlreadyDone
    if thing_not_ready():
        raise ThingNotReady
    ...
```

This practice does mean using lots of custom exception classes (which some
people are afraid of) - but that is okay.

## Logging exceptions

Use `logger.exception` in `except` blocks but pass a useful message - don't just
pass on the caught exception's message. Don't even format the exception's
message into the logged message - Sentry will pick up the original exception
automatically.

Doing this enables Sentry to group the logged errors together rather than
treating each logged exception as a new error. See
[Sentry's docs](https://docs.sentry.io/clients/python/integrations/logging/#usage)
for further info.

Don't do this:

```python
try:
    do_something()
except UnableToDoSomething as e:
    logger.exception(str(e))
```

or this:

```python
try:
    do_something()
except UnableToDoSomething as e:
    logger.exception("Unable to do something: %s" % e)
```

Instead, do this:

```python
try:
    do_something()
except UnableToDoSomething:
    logger.exception("Unable to do something")
```

If you do need to format data into the message string, don't use the `%`
operator. Instead, pass the parameters as args:
<https://docs.sentry.io/clients/python/integrations/logging/#usage>

```python
try:
    do_something(arg=x)
except UnableToDoSomething:
    logger.exception("Unable to do something with arg %s", x)
```

## Distinguish between anticipated and unanticipated exceptions

When calling functions that can raise exceptions, ensure your handling
distinguishes between _anticipated_ and _unanticipated_ exceptions. It generally
makes sense to use separate exception classes for anticipated exceptions and to
log any other exceptions to Sentry:

For example:

```py
try:
    some_usecase.do_something()
except some_usecase.UnableToDoSomething:
    # We know about this failure condition. No code change is required so we
    # don't log the error to Sentry.
    pass
except Exception:
    # This is *unanticipated* so we log the exception to Sentry as some change is
    # required to handle this more gracefully.
    logger.exception("Unable to do something")
```

The rule of thumb is that anything logged to Sentry requires a code change to
fix it. If nothing can be done (i.e. a vendor time-out), publish an application
event instead.

## Exception imports

Ensure exception classes are importable from the same location as functionality
that raise them.

For example, prefer:

```py
from octoenergy.domain import operations

try:
    operations.do_the_thing()
except operations.UnableToDoTheThing as e:
    ...
```

where the `UnableToDoTheThing` exception is importable from the `operations`
module, just like the `do_the_thing` function which can raise it.

This is simpler (i.e. fewer imports) and reads better than when the exception
class lives elsewhere:

```py
from octoenergy.domain import operations
from octoenergy.somewhere.other import exceptions

try:
    operations.do_the_thing()
except exceptions.UnableToDoTheThing as e:
    ...
```

In general, be wary of re-using the same exception type for different use-cases;
this can lead to ambiguity and bugs. Furthermore, it rarely makes sense to have
`exceptions.py` modules of exception classes used in many places. In general,
prefer to define exception types in the same module as where they are raised.
