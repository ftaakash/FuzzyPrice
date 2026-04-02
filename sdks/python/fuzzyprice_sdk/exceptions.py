class FuzzyPriceError(Exception):
    """Base exception for FuzzyPrice SDK"""
    pass


class AuthenticationError(FuzzyPriceError):
    """Raised when API key is invalid"""
    pass


class RateLimitError(FuzzyPriceError):
    """Raised when rate limit is exceeded"""
    pass
