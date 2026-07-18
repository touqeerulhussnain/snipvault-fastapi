

from typing import Optional


class SnipVaultException(Exception):
    
    def __init__(self,  status_code: int = 400, error_code: str = "snip_vault_error", technical_details: Optional[str] = None, user_details: Optional[str] = None):
        self.status_code = status_code
        self.error_code = error_code
        self.technical_details = technical_details
        self.user_details = user_details
        super().__init__(user_details)
        
        
class SnipNotFoundException(SnipVaultException):
    def __init__(self, status_code: int = 404, technical_details: Optional[str] = None, user_details: Optional[str] = None):
        super().__init__(status_code=status_code, error_code="snip_not_found", technical_details=technical_details, user_details=user_details)
class NotAuthorizeException(SnipVaultException):
    def __init__(self, status_code: int = 404, technical_details: Optional[str] = None, user_details: Optional[str] = None):
        super().__init__(status_code=status_code, error_code="not_authorized", technical_details=technical_details, user_details=user_details)
class SomethingWentWrong(SnipVaultException):
    def __init__(self, status_code: int = 404, technical_details: Optional[str] = None, user_details: Optional[str] = None):
        super().__init__(status_code=status_code, error_code="something_went_wrong", technical_details=technical_details, user_details=user_details)
class ServerError(SnipVaultException):
    def __init__(self, status_code: int = 500, technical_details: Optional[str] = None, user_details: Optional[str] = None):
        super().__init__(status_code=status_code, error_code="server_error", technical_details=technical_details, user_details=user_details)
class UserNotFound(SnipVaultException):
    def __init__(self, status_code: int = 404, technical_details: Optional[str] = None, user_details: Optional[str] = None):
        super().__init__(status_code=status_code, error_code="user_not_found", technical_details=technical_details, user_details=user_details)
