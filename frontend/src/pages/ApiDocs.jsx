import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Zap, Copy, Check, Key, Code, Rocket } from 'lucide-react';
import { api } from '@/lib/api';

export default function ApiDocs() {
  const [email, setEmail] = useState('');
  const [generatedKey, setGeneratedKey] = useState(null);
  const [loading, setLoading] = useState(false);
  const [copied, setCopied] = useState(false);
  const [testApiKey, setTestApiKey] = useState('');
  const [testResult, setTestResult] = useState(null);
  const [testLoading, setTestLoading] = useState(false);

  const generateKey = async () => {
    if (!email || !email.includes('@')) {
      alert('Please enter a valid email address');
      return;
    }

    setLoading(true);
    try {
      const data = await api.generateApiKey(email, 'free');
      setGeneratedKey(data);
    } catch (error) {
      alert('Error: ' + (error.response?.data?.detail || error.message));
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const testEndpoint = async () => {
    if (!testApiKey) {
      alert('Please enter an API key');
      return;
    }

    setTestLoading(true);
    try {
      const data = await api.calculatePrice(testApiKey, {
        demand_level: 60,
        weather_severity: 5,
        driver_availability: 40,
        distance_km: 8,
        base_fee: 5.0,
      });
      setTestResult(data);
    } catch (error) {
      alert('Error: ' + (error.response?.data?.detail || error.message));
    } finally {
      setTestLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-50 to-white">
      {/* Header */}
      <header className="border-b bg-white/80 backdrop-blur-sm sticky top-0 z-50">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <Link to="/" className="flex items-center gap-2">
              <div className="h-10 w-10 bg-gradient-to-br from-blue-600 to-purple-600 rounded-lg flex items-center justify-center">
                <Zap className="h-6 w-6 text-white" />
              </div>
              <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                FuzzyPrice
              </h1>
            </Link>
            <nav className="flex gap-4">
              <Link to="/">
                <Button variant="ghost">Home</Button>
              </Link>
              <Link to="/simulator">
                <Button variant="ghost">Simulator</Button>
              </Link>
            </nav>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-4 py-8">
        <div className="mb-8">
          <h2 className="text-4xl font-bold mb-2">API Documentation</h2>
          <p className="text-slate-600">
            Get started with FuzzyPrice API in minutes. Generate your API key and start making requests.
          </p>
        </div>

        <div className="grid lg:grid-cols-3 gap-8">
          {/* Left - Generate API Key */}
          <div className="lg:col-span-1 space-y-6">
            <Card className="border-2 border-blue-200">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Key className="h-5 w-5" />
                  Generate API Key
                </CardTitle>
                <CardDescription>Get instant access to FuzzyPrice API</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {!generatedKey ? (
                  <>
                    <div>
                      <label className="block text-sm font-medium mb-2">Email Address</label>
                      <Input
                        type="email"
                        placeholder="your@email.com"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                      />
                    </div>
                    <Button onClick={generateKey} disabled={loading} className="w-full">
                      {loading ? 'Generating...' : 'Generate Free API Key'}
                    </Button>
                    <p className="text-xs text-slate-500">
                      Free tier: 1,000 requests/day
                    </p>
                  </>
                ) : (
                  <>
                    <Alert className="border-green-200 bg-green-50">
                      <AlertDescription>
                        <p className="font-medium text-green-800 mb-2">API Key Generated!</p>
                        <div className="bg-white p-2 rounded border border-green-200 font-mono text-xs break-all">
                          {generatedKey.api_key}
                        </div>
                        <Button
                          variant="outline"
                          size="sm"
                          className="mt-2 w-full"
                          onClick={() => copyToClipboard(generatedKey.api_key)}
                        >
                          {copied ? (
                            <><Check className="h-4 w-4 mr-2" /> Copied!</>
                          ) : (
                            <><Copy className="h-4 w-4 mr-2" /> Copy Key</>
                          )}
                        </Button>
                      </AlertDescription>
                    </Alert>
                    <div className="space-y-2 text-sm">
                      <p><strong>Tier:</strong> {generatedKey.tier}</p>
                      <p><strong>Daily Limit:</strong> {generatedKey.daily_limit.toLocaleString()} requests</p>
                    </div>
                    <Button
                      variant="outline"
                      className="w-full"
                      onClick={() => setGeneratedKey(null)}
                    >
                      Generate Another Key
                    </Button>
                  </>
                )}
              </CardContent>
            </Card>

            {/* Rate Limiting Tiers */}
            <Card>
              <CardHeader>
                <CardTitle>Rate Limiting Tiers</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="flex justify-between items-center">
                  <span className="font-medium">Demo</span>
                  <Badge variant="secondary">100/day</Badge>
                </div>
                <div className="flex justify-between items-center">
                  <span className="font-medium">Free</span>
                  <Badge variant="secondary">1,000/day</Badge>
                </div>
                <div className="flex justify-between items-center">
                  <span className="font-medium">Pro</span>
                  <Badge variant="secondary">50,000/day</Badge>
                </div>
                <div className="flex justify-between items-center">
                  <span className="font-medium">Enterprise</span>
                  <Badge variant="secondary">Unlimited</Badge>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Right - API Documentation */}
          <div className="lg:col-span-2 space-y-6">
            <Tabs defaultValue="calculate">
              <TabsList className="grid w-full grid-cols-3">
                <TabsTrigger value="calculate">Calculate Price</TabsTrigger>
                <TabsTrigger value="batch">Batch</TabsTrigger>
                <TabsTrigger value="integration">Integration</TabsTrigger>
              </TabsList>

              {/* Calculate Price Endpoint */}
              <TabsContent value="calculate" className="space-y-4">
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Code className="h-5 w-5" />
                      POST /api/v1/price/calculate
                    </CardTitle>
                    <CardDescription>Calculate dynamic price for a single delivery</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div>
                      <h4 className="font-semibold mb-2">Request Body</h4>
                      <pre className="bg-slate-100 p-4 rounded-md overflow-x-auto text-sm">
{`{
  "demand_level": 75,
  "weather_severity": 8,
  "driver_availability": 25,
  "distance_km": 15,
  "base_fee": 5.0
}`}
                      </pre>
                    </div>

                    <div>
                      <h4 className="font-semibold mb-2">Headers</h4>
                      <pre className="bg-slate-100 p-4 rounded-md text-sm">
{`X-API-Key: your_api_key_here
Content-Type: application/json`}
                      </pre>
                    </div>

                    <div>
                      <h4 className="font-semibold mb-2">Response</h4>
                      <pre className="bg-slate-100 p-4 rounded-md overflow-x-auto text-sm">
{`{
  "request_id": "uuid",
  "modifier": 2.07,
  "final_fee": 10.35,
  "driver_bonus": false,
  "explanation": "Very high surge due to...",
  "rules_fired": [
    {
      "rule": "High Demand + Scarce Drivers",
      "strength": 0.667
    }
  ],
  "inference_ms": 0.24,
  "cached": false
}`}
                      </pre>
                    </div>

                    {/* Live Test */}
                    <div className="border-t pt-4">
                      <h4 className="font-semibold mb-3">Try It Live</h4>
                      <div className="space-y-3">
                        <Input
                          placeholder="Enter your API key"
                          value={testApiKey}
                          onChange={(e) => setTestApiKey(e.target.value)}
                        />
                        <Button onClick={testEndpoint} disabled={testLoading} className="w-full">
                          {testLoading ? 'Testing...' : 'Test Endpoint'}
                        </Button>
                        {testResult && (
                          <div className="bg-green-50 border border-green-200 p-4 rounded-md">
                            <p className="font-semibold text-green-800 mb-2">Success!</p>
                            <pre className="text-xs overflow-x-auto">
                              {JSON.stringify(testResult, null, 2)}
                            </pre>
                          </div>
                        )}
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>

              {/* Batch Endpoint */}
              <TabsContent value="batch" className="space-y-4">
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Code className="h-5 w-5" />
                      POST /api/v1/price/batch
                    </CardTitle>
                    <CardDescription>Calculate prices for multiple scenarios (max 100)</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div>
                      <h4 className="font-semibold mb-2">Request Body</h4>
                      <pre className="bg-slate-100 p-4 rounded-md overflow-x-auto text-sm">
{`{
  "scenarios": [
    {
      "scenario_name": "Peak Hour",
      "demand_level": 85,
      "weather_severity": 3,
      "driver_availability": 30,
      "distance_km": 10,
      "base_fee": 5.0
    },
    {
      "scenario_name": "Late Night",
      "demand_level": 40,
      "weather_severity": 2,
      "driver_availability": 60,
      "distance_km": 12,
      "base_fee": 5.0
    }
  ]
}`}
                      </pre>
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>

              {/* Integration Guide */}
              <TabsContent value="integration" className="space-y-4">
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Rocket className="h-5 w-5" />
                      4-Step Integration Guide
                    </CardTitle>
                    <CardDescription>Go live in under 30 minutes</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-6">
                    <div>
                      <div className="flex items-center gap-3 mb-3">
                        <div className="h-8 w-8 bg-blue-600 text-white rounded-full flex items-center justify-center font-bold">
                          1
                        </div>
                        <h4 className="font-semibold">Get API Key</h4>
                      </div>
                      <p className="text-sm text-slate-600 ml-11">
                        Generate your free API key using the form on the left. Save it securely.
                      </p>
                    </div>

                    <div>
                      <div className="flex items-center gap-3 mb-3">
                        <div className="h-8 w-8 bg-blue-600 text-white rounded-full flex items-center justify-center font-bold">
                          2
                        </div>
                        <h4 className="font-semibold">Install SDK (Optional)</h4>
                      </div>
                      <pre className="bg-slate-100 p-4 rounded-md text-sm ml-11">
{`# Python
pip install fuzzyprice-sdk

# Node.js
npm install fuzzyprice-sdk`}
                      </pre>
                    </div>

                    <div>
                      <div className="flex items-center gap-3 mb-3">
                        <div className="h-8 w-8 bg-blue-600 text-white rounded-full flex items-center justify-center font-bold">
                          3
                        </div>
                        <h4 className="font-semibold">Make Your First Call</h4>
                      </div>
                      <pre className="bg-slate-100 p-4 rounded-md text-sm ml-11 overflow-x-auto">
{`// JavaScript Example
const response = await fetch(
  'https://your-api.com/api/v1/price/calculate',
  {
    method: 'POST',
    headers: {
      'X-API-Key': 'your_api_key',
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      demand_level: 60,
      weather_severity: 5,
      driver_availability: 40,
      distance_km: 8,
      base_fee: 5.0
    })
  }
);
const data = await response.json();
console.log(data.final_fee);
`}
                      </pre>
                    </div>

                    <div>
                      <div className="flex items-center gap-3 mb-3">
                        <div className="h-8 w-8 bg-blue-600 text-white rounded-full flex items-center justify-center font-bold">
                          4
                        </div>
                        <h4 className="font-semibold">Show Explanation to Users</h4>
                      </div>
                      <p className="text-sm text-slate-600 ml-11">
                        Display the <code className="bg-slate-100 px-1 py-0.5 rounded">explanation</code> field
                        and <code className="bg-slate-100 px-1 py-0.5 rounded">driver_bonus</code> flag in your UI
                        for transparent, user-friendly pricing.
                      </p>
                    </div>

                    <Alert className="ml-11">
                      <AlertDescription>
                        <p className="font-medium mb-1">Need help?</p>
                        <p className="text-sm">Try the <Link to="/simulator" className="text-blue-600 hover:underline">interactive simulator</Link> first to understand how fuzzy pricing works.</p>
                      </AlertDescription>
                    </Alert>
                  </CardContent>
                </Card>
              </TabsContent>
            </Tabs>
          </div>
        </div>
      </div>
    </div>
  );
}
