class FuzzyPriceError extends Error {
  constructor(message) {
    super(message);
    this.name = 'FuzzyPriceError';
  }
}

class AuthenticationError extends FuzzyPriceError {
  constructor(message = 'Invalid API key') {
    super(message);
    this.name = 'AuthenticationError';
  }
}

class RateLimitError extends FuzzyPriceError {
  constructor(message = 'Rate limit exceeded') {
    super(message);
    this.name = 'RateLimitError';
  }
}

class FuzzyPriceClient {
  /**
   * FuzzyPrice API Client
   * @param {Object} config - Configuration options
   * @param {string} config.apiKey - Your FuzzyPrice API key
   * @param {string} [config.baseUrl='https://api.fuzzyprice.com'] - API base URL
   * @param {number} [config.timeout=10000] - Request timeout in milliseconds
   * @param {number} [config.maxRetries=3] - Maximum number of retry attempts
   */
  constructor({ apiKey, baseUrl = 'https://api.fuzzyprice.com', timeout = 10000, maxRetries = 3 }) {
    if (!apiKey) {
      throw new Error('API key is required');
    }

    this.apiKey = apiKey;
    this.baseUrl = baseUrl.replace(/\/$/, '');
    this.timeout = timeout;
    this.maxRetries = maxRetries;
  }

  /**
   * Make HTTP request with retry logic
   * @private
   */
  async _makeRequest(method, endpoint, data = null) {
    const url = `${this.baseUrl}${endpoint}`;

    for (let attempt = 0; attempt < this.maxRetries; attempt++) {
      try {
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), this.timeout);

        const options = {
          method,
          headers: {
            'X-API-Key': this.apiKey,
            'Content-Type': 'application/json',
            'User-Agent': 'fuzzyprice-javascript/1.0.0'
          },
          signal: controller.signal
        };

        if (data) {
          options.body = JSON.stringify(data);
        }

        const response = await fetch(url, options);
        clearTimeout(timeoutId);

        if (response.status === 401) {
          throw new AuthenticationError();
        } else if (response.status === 429) {
          throw new RateLimitError();
        } else if (response.status >= 400) {
          const error = await response.json();
          throw new FuzzyPriceError(error.detail || 'Unknown error');
        }

        return await response.json();

      } catch (error) {
        if (error instanceof AuthenticationError || error instanceof RateLimitError) {
          throw error;
        }

        if (attempt === this.maxRetries - 1) {
          throw new FuzzyPriceError(`Request failed: ${error.message}`);
        }

        // Exponential backoff
        await new Promise(resolve => setTimeout(resolve, Math.pow(2, attempt) * 1000));
      }
    }

    throw new FuzzyPriceError('Max retries exceeded');
  }

  /**
   * Calculate dynamic price for a single delivery
   * @param {Object} params - Price calculation parameters
   * @param {number} params.demandLevel - Demand level 0-100%
   * @param {number} params.weatherSeverity - Weather severity 0-10
   * @param {number} params.driverAvailability - Driver availability 0-100%
   * @param {number} params.distanceKm - Distance in kilometers 0-25
   * @param {number} [params.baseFee=5.0] - Base delivery fee
   * @param {boolean} [params.explain=true] - Include explanation
   * @returns {Promise<Object>} Price calculation results
   */
  async calculatePrice({
    demandLevel,
    weatherSeverity,
    driverAvailability,
    distanceKm,
    baseFee = 5.0,
    explain = true
  }) {
    const data = {
      demand_level: demandLevel,
      weather_severity: weatherSeverity,
      driver_availability: driverAvailability,
      distance_km: distanceKm,
      base_fee: baseFee,
      explain
    };

    return await this._makeRequest('POST', '/api/v1/price/calculate', data);
  }

  /**
   * Calculate prices for multiple scenarios
   * @param {Array<Object>} scenarios - Array of scenario objects
   * @returns {Promise<Object>} Batch calculation results
   */
  async calculateBatch(scenarios) {
    return await this._makeRequest('POST', '/api/v1/price/batch', { scenarios });
  }

  /**
   * Get detailed explanation for a past request
   * @param {string} requestId - The request ID from a previous calculation
   * @returns {Promise<Object>} Detailed explanation
   */
  async getExplanation(requestId) {
    return await this._makeRequest('GET', `/api/v1/price/explain/${requestId}`);
  }

  /**
   * Get public analytics summary
   * @returns {Promise<Object>} Analytics data
   */
  async getAnalytics() {
    // Analytics endpoint doesn't require auth
    const response = await fetch(`${this.baseUrl}/api/v1/analytics/summary`);
    return await response.json();
  }
}

module.exports = {
  FuzzyPriceClient,
  FuzzyPriceError,
  AuthenticationError,
  RateLimitError
};
