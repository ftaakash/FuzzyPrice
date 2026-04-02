import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { Zap, Plus, Trash2, Play } from 'lucide-react';
import { ScatterChart, Scatter, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { api } from '@/lib/api';

export default function ScenarioTester() {
  // Note: In production, API keys should be stored securely (e.g., httpOnly cookies, session storage)
  // For this demo/testing interface, we use sessionStorage as a safer alternative to localStorage
  const [apiKey, setApiKey] = useState(sessionStorage.getItem('fuzzyprice_api_key') || '');
  const [scenarios, setScenarios] = useState([
    { id: 'scenario-1', name: 'Peak Hour', demand: 85, weather: 3, drivers: 30, distance: 10, baseFee: 5 },
    { id: 'scenario-2', name: 'Late Night', demand: 40, weather: 2, drivers: 60, distance: 12, baseFee: 5 },
    { id: 'scenario-3', name: 'Rainy Day', demand: 70, weather: 8, drivers: 40, distance: 8, baseFee: 5 },
  ]);
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);

  const addScenario = () => {
    const newId = `scenario-${Date.now()}`;
    setScenarios([
      ...scenarios,
      { id: newId, name: `Scenario ${scenarios.length + 1}`, demand: 50, weather: 5, drivers: 50, distance: 10, baseFee: 5 }
    ]);
  };

  const removeScenario = (index) => {
    setScenarios(scenarios.filter((_, i) => i !== index));
  };

  const updateScenario = (index, field, value) => {
    const updated = [...scenarios];
    updated[index][field] = field === 'name' ? value : parseFloat(value) || 0;
    setScenarios(updated);
  };

  const runBatchTest = async () => {
    if (!apiKey) {
      alert('Please enter an API key first.');
      return;
    }

    setLoading(true);
    try {
      const scenariosData = scenarios.map(s => ({
        scenario_name: s.name,
        demand_level: s.demand,
        weather_severity: s.weather,
        driver_availability: s.drivers,
        distance_km: s.distance,
        base_fee: s.baseFee
      }));

      const data = await api.calculateBatch(apiKey, scenariosData);
      setResults(data);
      sessionStorage.setItem('fuzzyprice_api_key', apiKey);
    } catch (error) {
      console.error('Error running batch test:', error);
      alert('Error: ' + (error.response?.data?.detail || error.message));
    } finally {
      setLoading(false);
    }
  };

  const getModifierColor = (modifier) => {
    if (modifier < 1.0) return '#3b82f6'; // blue - discount
    if (modifier < 1.3) return '#10b981'; // green - normal
    if (modifier < 1.6) return '#f59e0b'; // orange - medium
    if (modifier < 2.0) return '#ef4444'; // red - high
    return '#dc2626'; // dark red - very high
  };

  const scatterData = results ? results.results.map((r, i) => ({
    x: scenarios[i].demand,
    y: r.modifier,
    name: r.scenario_name,
    color: getModifierColor(r.modifier)
  })) : [];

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
              <Link to="/docs">
                <Button variant="ghost">API Docs</Button>
              </Link>
            </nav>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-4 py-8">
        <div className="mb-8">
          <h2 className="text-4xl font-bold mb-2">Scenario Tester</h2>
          <p className="text-slate-600">
            Test multiple pricing scenarios simultaneously and visualize results with heatmaps and scatter plots
          </p>
        </div>

        <div className="grid lg:grid-cols-3 gap-8">
          {/* Left - Input Scenarios */}
          <div className="lg:col-span-2 space-y-6">
            {/* API Key */}
            <Card>
              <CardHeader>
                <CardTitle>API Key</CardTitle>
              </CardHeader>
              <CardContent>
                <Input
                  type="text"
                  value={apiKey}
                  onChange={(e) => setApiKey(e.target.value)}
                  placeholder="fp_xxxxxxxxxxxxxx"
                />
                <p className="text-sm text-slate-500 mt-2">
                  Don't have one? <Link to="/docs" className="text-blue-600 hover:underline">Get API key</Link>
                </p>
              </CardContent>
            </Card>

            {/* Scenarios Builder */}
            <Card>
              <CardHeader>
                <div className="flex justify-between items-center">
                  <div>
                    <CardTitle>Test Scenarios</CardTitle>
                    <CardDescription>Configure multiple scenarios for batch testing</CardDescription>
                  </div>
                  <Button onClick={addScenario} size="sm" className="gap-2">
                    <Plus className="h-4 w-4" /> Add Scenario
                  </Button>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {scenarios.map((scenario) => (
                    <div key={scenario.id} className="p-4 border rounded-lg space-y-3">
                      <div className="flex justify-between items-center">
                        <Input
                          value={scenario.name}
                          onChange={(e) => updateScenario(scenarios.indexOf(scenario), 'name', e.target.value)}
                          className="font-medium max-w-xs"
                        />
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => removeScenario(scenarios.indexOf(scenario))}
                          disabled={scenarios.length === 1}
                        >
                          <Trash2 className="h-4 w-4 text-red-500" />
                        </Button>
                      </div>
                      <div className="grid grid-cols-5 gap-3">
                        <div>
                          <label className="text-xs text-slate-600">Demand %</label>
                          <Input
                            type="number"
                            min="0"
                            max="100"
                            value={scenario.demand}
                            onChange={(e) => updateScenario(scenarios.indexOf(scenario), 'demand', e.target.value)}
                          />
                        </div>
                        <div>
                          <label className="text-xs text-slate-600">Weather</label>
                          <Input
                            type="number"
                            min="0"
                            max="10"
                            value={scenario.weather}
                            onChange={(e) => updateScenario(scenarios.indexOf(scenario), 'weather', e.target.value)}
                          />
                        </div>
                        <div>
                          <label className="text-xs text-slate-600">Drivers %</label>
                          <Input
                            type="number"
                            min="0"
                            max="100"
                            value={scenario.drivers}
                            onChange={(e) => updateScenario(scenarios.indexOf(scenario), 'drivers', e.target.value)}
                          />
                        </div>
                        <div>
                          <label className="text-xs text-slate-600">Distance</label>
                          <Input
                            type="number"
                            min="0"
                            max="25"
                            value={scenario.distance}
                            onChange={(e) => updateScenario(scenarios.indexOf(scenario), 'distance', e.target.value)}
                          />
                        </div>
                        <div>
                          <label className="text-xs text-slate-600">Base Fee</label>
                          <Input
                            type="number"
                            min="1"
                            max="20"
                            step="0.5"
                            value={scenario.baseFee}
                            onChange={(e) => updateScenario(scenarios.indexOf(scenario), 'baseFee', e.target.value)}
                          />
                        </div>
                      </div>
                    </div>
                  ))}
                </div>

                <Button
                  onClick={runBatchTest}
                  disabled={loading}
                  className="w-full mt-4"
                  size="lg"
                >
                  {loading ? 'Running Tests...' : (
                    <><Play className="h-4 w-4 mr-2" /> Run Batch Test ({scenarios.length} scenarios)</>
                  )}
                </Button>
              </CardContent>
            </Card>
          </div>

          {/* Right - Results & Visualization */}
          <div className="space-y-6">
            {results && (
              <>
                {/* Summary Stats */}
                <Card>
                  <CardHeader>
                    <CardTitle>Test Summary</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-3">
                    <div className="flex justify-between">
                      <span className="text-slate-600">Total Scenarios:</span>
                      <Badge variant="secondary">{results.total_scenarios}</Badge>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-slate-600">Total Time:</span>
                      <Badge variant="secondary">{results.total_ms.toFixed(2)}ms</Badge>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-slate-600">Avg per Scenario:</span>
                      <Badge variant="secondary">
                        {(results.total_ms / results.total_scenarios).toFixed(2)}ms
                      </Badge>
                    </div>
                  </CardContent>
                </Card>

                {/* Results Table */}
                <Card>
                  <CardHeader>
                    <CardTitle>Results</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-2 max-h-96 overflow-y-auto">
                      {results.results.map((result) => (
                        <div key={`result-${result.scenario_name || result.inputs.scenario_name}-${result.modifier}`} className="p-3 border rounded-lg">
                          <div className="flex justify-between items-start mb-2">
                            <span className="font-medium text-sm">{result.scenario_name || result.inputs.scenario_name}</span>
                            <Badge
                              style={{ backgroundColor: getModifierColor(result.modifier), color: 'white' }}
                            >
                              {result.modifier}x
                            </Badge>
                          </div>
                          <div className="text-xl font-bold text-blue-600 mb-1">
                            ${result.final_fee.toFixed(2)}
                          </div>
                          {result.driver_bonus && (
                            <Badge variant="outline" className="text-xs">
                              Driver Bonus
                            </Badge>
                          )}
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              </>
            )}
          </div>
        </div>

        {/* Visualization */}
        {results && (
          <div className="mt-8">
            <Card>
              <CardHeader>
                <CardTitle>Demand vs. Price Modifier</CardTitle>
                <CardDescription>Scatter plot showing relationship between demand and pricing</CardDescription>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={400}>
                  <ScatterChart margin={{ top: 20, right: 20, bottom: 20, left: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis
                      type="number"
                      dataKey="x"
                      name="Demand"
                      unit="%"
                      label={{ value: 'Demand Level (%)', position: 'bottom' }}
                    />
                    <YAxis
                      type="number"
                      dataKey="y"
                      name="Modifier"
                      unit="x"
                      label={{ value: 'Price Modifier', angle: -90, position: 'left' }}
                    />
                    <Tooltip
                      cursor={{ strokeDasharray: '3 3' }}
                      content={({ active, payload }) => {
                        if (active && payload && payload.length) {
                          const data = payload[0].payload;
                          return (
                            <div className="bg-white p-3 border rounded-lg shadow-lg">
                              <p className="font-medium">{data.name}</p>
                              <p className="text-sm">Demand: {data.x}%</p>
                              <p className="text-sm">Modifier: {data.y}x</p>
                            </div>
                          );
                        }
                        return null;
                      }}
                    />
                    <Scatter data={scatterData}>
                      {scatterData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Scatter>
                  </ScatterChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </div>
        )}
      </div>
    </div>
  );
}
