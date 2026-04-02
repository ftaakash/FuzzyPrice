import React, { useEffect, useState, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { ArrowRight, Zap, Target, TrendingUp, Users } from 'lucide-react';
import { api } from '@/lib/api';

export default function Landing() {
  const [analytics, setAnalytics] = useState(null);

  const fetchAnalytics = useCallback(async () => {
    try {
      const data = await api.getAnalytics();
      setAnalytics(data);
    } catch (error) {
      console.error('Error fetching analytics:', error);
    }
  }, []);

  useEffect(() => {
    fetchAnalytics();
    const interval = setInterval(fetchAnalytics, 5000);
    return () => clearInterval(interval);
  }, [fetchAnalytics]);

  const handleDownload = (filename) => {
    // Create a temporary anchor element to trigger download
    const link = document.createElement('a');
    link.href = `/downloads/${filename}`;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-50 to-white">
      {/* Header */}
      <header className="border-b bg-white/80 backdrop-blur-sm sticky top-0 z-50">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <div className="h-10 w-10 bg-gradient-to-br from-blue-600 to-purple-600 rounded-lg flex items-center justify-center">
                <Zap className="h-6 w-6 text-white" />
              </div>
              <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                FuzzyPrice
              </h1>
            </div>
            <nav className="flex gap-4">
              <Link to="/simulator">
                <Button variant="ghost">Simulator</Button>
              </Link>
              <Link to="/scenarios">
                <Button variant="ghost">Scenarios</Button>
              </Link>
              <Link to="/docs">
                <Button variant="ghost">API Docs</Button>
              </Link>
              <Link to="/simulator">
                <Button>Try Now</Button>
              </Link>
            </nav>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="container mx-auto px-4 py-20 text-center">
        <div className="max-w-4xl mx-auto space-y-6">
          <Badge className="mb-4" variant="secondary">
            Production-Grade Fuzzy Logic Pricing
          </Badge>
          <h2 className="text-5xl md:text-6xl font-bold leading-tight">
            Dynamic Pricing That{' '}
            <span className="bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
              Makes Sense
            </span>
          </h2>
          <p className="text-xl text-slate-600 max-w-2xl mx-auto">
            Replace arbitrary surge multipliers with explainable, continuous fuzzy logic pricing.
            Fair for drivers, transparent for customers, smart for your business.
          </p>
          <div className="flex gap-4 justify-center mt-8">
            <Link to="/simulator">
              <Button size="lg" className="gap-2">
                Try Interactive Demo <ArrowRight className="h-4 w-4" />
              </Button>
            </Link>
            <Link to="/docs">
              <Button size="lg" variant="outline">
                View Documentation
              </Button>
            </Link>
            <Button 
              size="lg" 
              variant="secondary"
              onClick={() => handleDownload('fuzzyprice-complete.zip')}
            >
              Download Project
            </Button>
          </div>

          {/* Live Counter */}
          {analytics && (
            <div className="mt-12 inline-block">
              <Card className="border-2 border-blue-100 bg-blue-50/50">
                <CardContent className="flex items-center gap-6 p-6">
                  <div className="text-left">
                    <p className="text-sm text-slate-600 font-medium">Live API Calls</p>
                    <p className="text-3xl font-bold text-blue-600">
                      {analytics.total_requests.toLocaleString()}
                    </p>
                  </div>
                  <div className="h-12 w-px bg-slate-300" />
                  <div className="text-left">
                    <p className="text-sm text-slate-600 font-medium">Avg Modifier</p>
                    <p className="text-3xl font-bold text-purple-600">{analytics.modifier_avg}x</p>
                  </div>
                  <div className="h-12 w-px bg-slate-300" />
                  <div className="text-left">
                    <p className="text-sm text-slate-600 font-medium">P95 Modifier</p>
                    <p className="text-3xl font-bold text-orange-600">{analytics.modifier_p95}x</p>
                  </div>
                </CardContent>
              </Card>
            </div>
          )}
        </div>
      </section>

      {/* Features Section */}
      <section className="container mx-auto px-4 py-20">
        <div className="text-center mb-12">
          <h3 className="text-3xl font-bold mb-4">Why FuzzyPrice?</h3>
          <p className="text-slate-600 max-w-2xl mx-auto">
            Traditional surge pricing uses arbitrary rules. FuzzyPrice uses fuzzy logic for nuanced,
            continuous pricing based on real conditions.
          </p>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
          <Card className="border-2 hover:border-blue-200 transition-colors">
            <CardHeader>
              <div className="h-12 w-12 bg-blue-100 rounded-lg flex items-center justify-center mb-4">
                <Target className="h-6 w-6 text-blue-600" />
              </div>
              <CardTitle>Explainable Pricing</CardTitle>
            </CardHeader>
            <CardContent>
              <CardDescription>
                Every price comes with a human-readable explanation. Users understand why prices vary.
              </CardDescription>
            </CardContent>
          </Card>

          <Card className="border-2 hover:border-purple-200 transition-colors">
            <CardHeader>
              <div className="h-12 w-12 bg-purple-100 rounded-lg flex items-center justify-center mb-4">
                <TrendingUp className="h-6 w-6 text-purple-600" />
              </div>
              <CardTitle>Continuous Curve</CardTitle>
            </CardHeader>
            <CardContent>
              <CardDescription>
                No sudden price spikes. Fuzzy logic creates smooth, gradual price transitions.
              </CardDescription>
            </CardContent>
          </Card>

          <Card className="border-2 hover:border-green-200 transition-colors">
            <CardHeader>
              <div className="h-12 w-12 bg-green-100 rounded-lg flex items-center justify-center mb-4">
                <Users className="h-6 w-6 text-green-600" />
              </div>
              <CardTitle>Driver Fairness</CardTitle>
            </CardHeader>
            <CardContent>
              <CardDescription>
                Automatic driver bonus flag for partial-surge conditions. Better compensation during tough deliveries.
              </CardDescription>
            </CardContent>
          </Card>

          <Card className="border-2 hover:border-orange-200 transition-colors">
            <CardHeader>
              <div className="h-12 w-12 bg-orange-100 rounded-lg flex items-center justify-center mb-4">
                <Zap className="h-6 w-6 text-orange-600" />
              </div>
              <CardTitle>Lightning Fast</CardTitle>
            </CardHeader>
            <CardContent>
              <CardDescription>
                Sub-1ms inference latency. 28 Mamdani rules evaluated in real-time with centroid defuzzification.
              </CardDescription>
            </CardContent>
          </Card>
        </div>
      </section>

      {/* CTA Section */}
      <section className="bg-gradient-to-r from-blue-600 to-purple-600 text-white py-20">
        <div className="container mx-auto px-4 text-center">
          <h3 className="text-4xl font-bold mb-4">Ready to Get Started?</h3>
          <p className="text-xl text-blue-100 mb-8 max-w-2xl mx-auto">
            Integrate FuzzyPrice into your app in under 30 minutes. Free tier includes 1,000 requests/day.
          </p>
          <div className="flex gap-4 justify-center">
            <Link to="/simulator">
              <Button size="lg" variant="secondary" className="gap-2">
                Try Interactive Simulator <ArrowRight className="h-4 w-4" />
              </Button>
            </Link>
            <Link to="/docs">
              <Button size="lg" variant="outline" className="bg-transparent border-white text-white hover:bg-white/10">
                Get API Key
              </Button>
            </Link>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t bg-slate-50 py-8">
        <div className="container mx-auto px-4">
          <div className="grid md:grid-cols-2 gap-8 mb-6">
            <div>
              <h3 className="font-semibold text-lg mb-3">Download Complete Project</h3>
              <p className="text-slate-600 mb-4">
                Get the full source code with backend (FastAPI + scikit-fuzzy), frontend (React + shadcn/ui), 
                and comprehensive documentation.
              </p>
              <div className="flex gap-3">
                <Button 
                  variant="outline" 
                  size="sm"
                  onClick={() => handleDownload('fuzzyprice-complete.zip')}
                >
                  Download ZIP (272KB)
                </Button>
                <Button 
                  variant="outline" 
                  size="sm"
                  onClick={() => handleDownload('fuzzyprice-platform.tar.gz')}
                >
                  Download TAR.GZ (49KB)
                </Button>
              </div>
            </div>
            <div>
              <h3 className="font-semibold text-lg mb-3">Project Structure</h3>
              <ul className="text-sm text-slate-600 space-y-1">
                <li>✓ Backend: FastAPI + Fuzzy Inference Engine</li>
                <li>✓ Frontend: React + Interactive Simulator</li>
                <li>✓ 28 Mamdani Rules Implementation</li>
                <li>✓ REST API with Authentication</li>
                <li>✓ Real-time Visualization</li>
                <li>✓ Complete Documentation</li>
              </ul>
            </div>
          </div>
          <div className="text-center text-slate-600 pt-6 border-t">
            <p>
              © 2026 FuzzyPrice Platform. Fuzzy Logic-Based Dynamic Pricing for Food Delivery.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}
