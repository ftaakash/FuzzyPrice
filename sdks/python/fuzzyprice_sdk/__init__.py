"""FuzzyPrice SDK for Python

A Python client library for the FuzzyPrice dynamic pricing API.
"""

from .client import FuzzyPriceClient
from .exceptions import FuzzyPriceError, AuthenticationError, RateLimitError

__version__ = '1.0.0'
__all__ = ['FuzzyPriceClient', 'FuzzyPriceError', 'AuthenticationError', 'RateLimitError']
