class MemberAlreadyExistsError(Exception):
    pass


class MobileNumberAlreadyRegisteredError(Exception):
    pass


class MemberNotFoundError(Exception):
    pass


class MemberNotApprovedError(Exception):
    pass


class MemberDeletedError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass


class InvalidOTPError(Exception):
    pass


class CannotBlockSelfError(Exception):
    pass


class CannotBlockAdminError(Exception):
    pass


class CannotBlockAsAdminError(Exception):
    pass


