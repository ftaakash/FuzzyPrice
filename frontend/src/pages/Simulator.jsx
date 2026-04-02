import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Slider } from '@/components/ui/slider';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from '@/components/ui/collapsible';
import { ChevronDown, Zap, TrendingUp, AlertCircle } from 'lucide-react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, Area, AreaChart, ReferenceLine } from 'recharts';
import { api } from '@/lib/api';

export default function Simulator() {
  // Note: In production, API keys should be stored securely (e.g., httpOnly cookies, session storage)
  // For this demo/testing interface, we use sessionStorage as a safer alternative to localStorage
  const [apiKey, setApiKey] = useState(sessionStorage.getItem('fuzzyprice_api_key') || '');
  const [demandLevel, setDemandLevel] = useState(50);
  const [weatherSeverity, setWeatherSeverity] = useState(5);
  const [driverAvailability, setDriverAvailability] = useState(50);
  const [distanceKm, setDistanceKm] = useState(10);
  const [baseFee, setBaseFee] = useState(5);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [showRules, setShowRules] = useState(false);

  const calculatePrice = async () => {
    if (!apiKey) {
      alert('Please enter an API key first. Get one from the API Docs page.');
      return;
    }

    setLoading(true);
    try {
      const data = await api.calculatePrice(apiKey, {
        demand_level: demandLevel,
        weather_severity: weatherSeverity,
        driver_availability: driverAvailability,
        distance_km: distanceKm,
        base_fee: baseFee,
      });
      setResult(data);
      sessionStorage.setItem('fuzzyprice_api_key', apiKey);
    } catch (error) {
      console.error('Error calculating price:', error);
      alert('Error: ' + (error.response?.data?.detail || error.message));
    } finally {
      setLoading(false);
    }
  };

  // Generate membership function data for visualization
  const generateMFData = (type, value) => {
    const data = [];
    let range, sets;

    if (type === 'demand') {
      range = Array.from({ length: 101 }, (_, i) => i);
      sets = { LOW: [0, 0, 25, 40], MEDIUM: [30, 50, 70], HIGH: [60, 75, 100, 100] };
    } else if (type === 'drivers') {
      range = Array.from({ length: 101 }, (_, i) => i);
      sets = { SCARCE: [0, 0, 20, 35], MODERATE: [25, 50, 75], AMPLE: [65, 80, 100, 100] };
    } else if (type === 'weather') {
      range = Array.from({ length: 11 }, (_, i) => i);
      sets = { CLEAR: [0, 0, 2, 4], MODERATE: [3, 5, 7], BAD: [6, 8, 10, 10] };
    } else if (type === 'distance') {
      range = Array.from({ length: 26 }, (_, i) => i);
      sets = { NEAR: [0, 0, 3, 6], MID: [5, 10, 15], FAR: [12, 18, 25, 25] };
    }

    range.forEach((x) => {
      const point = { x };
      Object.entries(sets).forEach(([name, params]) => {
        if (params.length === 3) {
          // Triangular
          const [a, b, c] = params;
          if (x <= a || x >= c) point[name] = 0;
          else if (x === b) point[name] = 1;
          else if (x < b) point[name] = (x - a) / (b - a);
          else point[name] = (c - x) / (c - b);
        } else {
          // Trapezoidal
          const [a, b, c, d] = params;
          if (x <= a || x >= d) point[name] = 0;
          else if (x >= b && x <= c) point[name] = 1;
          else if (x < b) point[name] = (x - a) / (b - a);
          else point[name] = (d - x) / (d - c);
        }
      });
      data.push(point);
    });

    return data;
  };

  const demandData = generateMFData('demand', demandLevel);
  const weatherData = generateMFData('weather', weatherSeverity);
  const driversData = generateMFData('drivers', driverAvailability);
  const distanceData = generateMFData('distance', distanceKm);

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
              <Link to="/docs">
                <Button variant="ghost">API Docs</Button>
              </Link>
            </nav>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-4 py-8">
        <div className="mb-8">
          <h2 className="text-4xl font-bold mb-2">Interactive Fuzzy Price Simulator</h2>
          <p className="text-slate-600">
            Adjust the input sliders to see how fuzzy logic calculates dynamic pricing in real-time
          </p>
        </div>

        <div className="grid lg:grid-cols-2 gap-8">
          {/* Left Panel - Input Controls */}
          <div className="space-y-6">
            {/* API Key Input */}
            <Card>
              <CardHeader>
                <CardTitle>API Key</CardTitle>
                <CardDescription>Enter your API key to test pricing</CardDescription>
              </CardHeader>
              <CardContent>
                <input
                  type="text"
                  value={apiKey}
                  onChange={(e) => setApiKey(e.target.value)}
                  placeholder="fp_xxxxxxxxxxxxxx"
                  className="w-full px-3 py-2 border rounded-md"
                />
                <p className="text-sm text-slate-500 mt-2">
                  Don't have one? <Link to="/docs" className="text-blue-600 hover:underline">Get API key</Link>
                </p>
              </CardContent>
            </Card>

            {/* Input Sliders */}
            <Card>
              <CardHeader>
                <CardTitle>Input Variables</CardTitle>
              </CardHeader>
              <CardContent className="space-y-6">
                <div>
                  <div className="flex justify-between mb-2">
                    <label className="font-medium">Demand Level</label>
                    <Badge variant="secondary">{demandLevel}%</Badge>
                  </div>
                  <Slider
                    value={[demandLevel]}
                    onValueChange={(v) => setDemandLevel(v[0])}
                    max={100}
                    step={1}
                    className="w-full"
                  />
                  <p className="text-xs text-slate-500 mt-1">Active orders / max capacity</p>
                </div>

                <div>
                  <div className="flex justify-between mb-2">
                    <label className="font-medium">Weather Severity</label>
                    <Badge variant="secondary">{weatherSeverity}/10</Badge>
                  </div>
                  <Slider
                    value={[weatherSeverity]}
                    onValueChange={(v) => setWeatherSeverity(v[0])}
                    max={10}
                    step={1}
                    className="w-full"
                  />
                  <p className="text-xs text-slate-500 mt-1">0=Clear, 5=Rain, 10=Storm</p>
                </div>

                <div>
                  <div className="flex justify-between mb-2">
                    <label className="font-medium">Driver Availability</label>
                    <Badge variant="secondary">{driverAvailability}%</Badge>
                  </div>
                  <Slider
                    value={[driverAvailability]}
                    onValueChange={(v) => setDriverAvailability(v[0])}
                    max={100}
                    step={1}
                    className="w-full"
                  />
                  <p className="text-xs text-slate-500 mt-1">Online drivers / total registered</p>
                </div>

                <div>
                  <div className="flex justify-between mb-2">
                    <label className="font-medium">Distance</label>
                    <Badge variant="secondary">{distanceKm} km</Badge>
                  </div>
                  <Slider
                    value={[distanceKm]}
                    onValueChange={(v) => setDistanceKm(v[0])}
                    max={25}
                    step={1}
                    className="w-full"
                  />
                  <p className="text-xs text-slate-500 mt-1">Delivery distance</p>
                </div>

                <div>
                  <div className="flex justify-between mb-2">
                    <label className="font-medium">Base Fee</label>
                    <Badge variant="secondary">${baseFee}</Badge>
                  </div>
                  <Slider
                    value={[baseFee]}
                    onValueChange={(v) => setBaseFee(v[0])}
                    max={20}
                    min={1}
                    step={0.5}
                    className="w-full"
                  />
                </div>

                <Button
                  onClick={calculatePrice}
                  disabled={loading}
                  className="w-full"
                  size="lg"
                >
                  {loading ? 'Calculating...' : 'Calculate Price'}
                </Button>
              </CardContent>
            </Card>
          </div>

          {/* Right Panel - Results & Visualization */}
          <div className="space-y-6">
            {/* Price Display */}
            {result && (
              <Card className="border-2 border-blue-200 bg-blue-50/30">
                <CardHeader>
                  <CardTitle className="flex items-center justify-between">
                    <span>Calculated Price</span>
                    <Badge variant="outline" className="text-xs">
                      {result.inference_ms}ms inference
                    </Badge>
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="text-center">
                    <div className="text-5xl font-bold text-blue-600 mb-2">
                      ${result.final_fee.toFixed(2)}
                    </div>
                    <div className="text-2xl text-slate-600">
                      {result.modifier}x multiplier
                    </div>
                  </div>

                  {result.driver_bonus && (
                    <div className="flex items-center justify-center gap-2 p-3 bg-green-100 rounded-md">
                      <TrendingUp className="h-5 w-5 text-green-600" />
                      <span className="font-medium text-green-700">Driver Bonus Activated</span>
                    </div>
                  )}

                  <div className="p-4 bg-white rounded-md border">
                    <div className="flex items-start gap-2">
                      <AlertCircle className="h-5 w-5 text-blue-600 mt-0.5 flex-shrink-0" />
                      <p className="text-sm text-slate-700">{result.explanation}</p>
                    </div>
                  </div>

                  {/* Rules Fired */}
                  {result.rules_fired && result.rules_fired.length > 0 && (
                    <Collapsible open={showRules} onOpenChange={setShowRules}>
                      <CollapsibleTrigger asChild>
                        <Button variant="outline" className="w-full" size="sm">
                          <span>View Fired Rules ({result.rules_fired.length})</span>
                          <ChevronDown className={`h-4 w-4 ml-2 transition-transform ${showRules ? 'rotate-180' : ''}`} />
                        </Button>
                      </CollapsibleTrigger>
                      <CollapsibleContent className="mt-3 space-y-2">
                        {result.rules_fired.map((rule) => (
                          <div key={rule.rule} className="p-3 bg-slate-100 rounded-md">
                            <div className="flex justify-between items-start">
                              <p className="text-sm font-medium text-slate-700">{rule.rule}</p>
                              <Badge variant="secondary" className="ml-2">
                                μ = {rule.strength}
                              </Badge>
                            </div>
                          </div>
                        ))}
                      </CollapsibleContent>
                    </Collapsible>
                  )}
                </CardContent>
              </Card>
            )}

            {/* Fuzzy Membership Visualization */}
            <Card>
              <CardHeader>
                <CardTitle>Fuzzy Membership Functions</CardTitle>
                <CardDescription>Real-time visualization of membership degrees</CardDescription>
              </CardHeader>
              <CardContent>
                <Tabs defaultValue="demand">
                  <TabsList className="grid w-full grid-cols-4">
                    <TabsTrigger value="demand">Demand</TabsTrigger>
                    <TabsTrigger value="weather">Weather</TabsTrigger>
                    <TabsTrigger value="drivers">Drivers</TabsTrigger>
                    <TabsTrigger value="distance">Distance</TabsTrigger>
                  </TabsList>

                  <TabsContent value="demand" className="mt-4">
                    <ResponsiveContainer width="100%" height={250}>
                      <AreaChart data={demandData}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="x" label={{ value: 'Demand (%)', position: 'bottom' }} />
                        <YAxis label={{ value: 'μ', angle: -90, position: 'left' }} />
                        <Tooltip />
                        <Area type="monotone" dataKey="LOW" stroke="#3b82f6" fill="#3b82f6" fillOpacity={0.3} />
                        <Area type="monotone" dataKey="MEDIUM" stroke="#f59e0b" fill="#f59e0b" fillOpacity={0.3} />
                        <Area type="monotone" dataKey="HIGH" stroke="#ef4444" fill="#ef4444" fillOpacity={0.3} />
                        <ReferenceLine x={demandLevel} stroke="#000" strokeWidth={2} strokeDasharray="3 3" label={{ value: `${demandLevel}%`, position: 'top' }} />
                      </AreaChart>
                    </ResponsiveContainer>
                  </TabsContent>

                  <TabsContent value="weather" className="mt-4">
                    <ResponsiveContainer width="100%" height={250}>
                      <AreaChart data={weatherData}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="x" label={{ value: 'Weather Severity', position: 'bottom' }} />
                        <YAxis label={{ value: 'μ', angle: -90, position: 'left' }} />
                        <Tooltip />
                        <Area type="monotone" dataKey="CLEAR" stroke="#10b981" fill="#10b981" fillOpacity={0.3} />
                        <Area type="monotone" dataKey="MODERATE" stroke="#f59e0b" fill="#f59e0b" fillOpacity={0.3} />
                        <Area type="monotone" dataKey="BAD" stroke="#ef4444" fill="#ef4444" fillOpacity={0.3} />
                        <ReferenceLine x={weatherSeverity} stroke="#000" strokeWidth={2} strokeDasharray="3 3" label={{ value: `${weatherSeverity}`, position: 'top' }} />
                      </AreaChart>
                    </ResponsiveContainer>
                  </TabsContent>

                  <TabsContent value="drivers" className="mt-4">
                    <ResponsiveContainer width="100%" height={250}>
                      <AreaChart data={driversData}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="x" label={{ value: 'Driver Availability (%)', position: 'bottom' }} />
                        <YAxis label={{ value: 'μ', angle: -90, position: 'left' }} />
                        <Tooltip />
                        <Area type="monotone" dataKey="SCARCE" stroke="#ef4444" fill="#ef4444" fillOpacity={0.3} />
                        <Area type="monotone" dataKey="MODERATE" stroke="#f59e0b" fill="#f59e0b" fillOpacity={0.3} />
                        <Area type="monotone" dataKey="AMPLE" stroke="#10b981" fill="#10b981" fillOpacity={0.3} />
                        <ReferenceLine x={driverAvailability} stroke="#000" strokeWidth={2} strokeDasharray="3 3" label={{ value: `${driverAvailability}%`, position: 'top' }} />
                      </AreaChart>
                    </ResponsiveContainer>
                  </TabsContent>

                  <TabsContent value="distance" className="mt-4">
                    <ResponsiveContainer width="100%" height={250}>
                      <AreaChart data={distanceData}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="x" label={{ value: 'Distance (km)', position: 'bottom' }} />
                        <YAxis label={{ value: 'μ', angle: -90, position: 'left' }} />
                        <Tooltip />
                        <Area type="monotone" dataKey="NEAR" stroke="#10b981" fill="#10b981" fillOpacity={0.3} />
                        <Area type="monotone" dataKey="MID" stroke="#f59e0b" fill="#f59e0b" fillOpacity={0.3} />
                        <Area type="monotone" dataKey="FAR" stroke="#ef4444" fill="#ef4444" fillOpacity={0.3} />
                        <ReferenceLine x={distanceKm} stroke="#000" strokeWidth={2} strokeDasharray="3 3" label={{ value: `${distanceKm}km`, position: 'top' }} />
                      </AreaChart>
                    </ResponsiveContainer>
                  </TabsContent>
                </Tabs>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
}
