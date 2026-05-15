"use client";

import { useState } from "react";
import { predictDisease } from "@/lib/api";
import { Card, CardContent, CardDescription, CardHeader, CardTitle, CardFooter } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { AlertCircle, ActivitySquare, Loader2 } from "lucide-react";

export default function HeartPredictPage() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  const [formData, setFormData] = useState({
    age: "",
    sex: "1",
    cp: "0",
    trestbps: "",
    chol: "",
    fbs: "0",
    restecg: "1",
    thalach: "",
    exang: "0",
    oldpeak: "",
    slope: "2",
    ca: "0",
    thal: "2"
  });

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSelectChange = (name: string, value: string) => {
    setFormData({ ...formData, [name]: value });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      // Convert string values to numbers
      const payload = {
        age: Number(formData.age),
        sex: Number(formData.sex),
        cp: Number(formData.cp),
        trestbps: Number(formData.trestbps),
        chol: Number(formData.chol),
        fbs: Number(formData.fbs),
        restecg: Number(formData.restecg),
        thalach: Number(formData.thalach),
        exang: Number(formData.exang),
        oldpeak: Number(formData.oldpeak),
        slope: Number(formData.slope),
        ca: Number(formData.ca),
        thal: Number(formData.thal)
      };

      const res = await predictDisease('heart', payload);
      setResult(res);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to connect to prediction service.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container py-10 max-w-4xl mx-auto">
      <div className="mb-8 flex flex-col items-center text-center">
        <div className="h-16 w-16 bg-red-100 text-red-600 rounded-full flex items-center justify-center mb-4">
          <ActivitySquare className="h-8 w-8" />
        </div>
        <h1 className="text-4xl font-extrabold tracking-tight lg:text-5xl mb-2">Heart Disease Risk Analysis</h1>
        <p className="text-muted-foreground text-lg max-w-2xl">
          Enter your health metrics below, and our pre-trained Deep Learning (MLP) model will estimate your cardiovascular risk.
        </p>
      </div>

      <div className="grid md:grid-cols-3 gap-6">
        <Card className="md:col-span-2 shadow-lg border-t-4 border-t-red-500">
          <CardHeader>
            <CardTitle>Health Metrics</CardTitle>
            <CardDescription>Fill out all fields for an accurate prediction.</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                
                <div className="space-y-2">
                  <Label htmlFor="age">Age</Label>
                  <Input id="age" name="age" type="number" required placeholder="e.g. 45" value={formData.age} onChange={handleChange} />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="sex">Sex</Label>
                  <Select value={formData.sex} onValueChange={(v) => handleSelectChange('sex', v)}>
                    <SelectTrigger><SelectValue placeholder="Select sex" /></SelectTrigger>
                    <SelectContent>
                      <SelectItem value="1">Male</SelectItem>
                      <SelectItem value="0">Female</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="cp">Chest Pain Type</Label>
                  <Select value={formData.cp} onValueChange={(v) => handleSelectChange('cp', v)}>
                    <SelectTrigger><SelectValue placeholder="Select pain type" /></SelectTrigger>
                    <SelectContent>
                      <SelectItem value="0">Typical Angina (0)</SelectItem>
                      <SelectItem value="1">Atypical Angina (1)</SelectItem>
                      <SelectItem value="2">Non-anginal Pain (2)</SelectItem>
                      <SelectItem value="3">Asymptomatic (3)</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="trestbps">Resting Blood Pressure (mm Hg)</Label>
                  <Input id="trestbps" name="trestbps" type="number" required placeholder="e.g. 120" value={formData.trestbps} onChange={handleChange} />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="chol">Serum Cholesterol (mg/dl)</Label>
                  <Input id="chol" name="chol" type="number" required placeholder="e.g. 200" value={formData.chol} onChange={handleChange} />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="fbs">Fasting Blood Sugar &gt; 120 mg/dl</Label>
                  <Select value={formData.fbs} onValueChange={(v) => handleSelectChange('fbs', v)}>
                    <SelectTrigger><SelectValue placeholder="Select status" /></SelectTrigger>
                    <SelectContent>
                      <SelectItem value="1">True</SelectItem>
                      <SelectItem value="0">False</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="restecg">Resting ECG Results</Label>
                  <Select value={formData.restecg} onValueChange={(v) => handleSelectChange('restecg', v)}>
                    <SelectTrigger><SelectValue placeholder="Select ECG result" /></SelectTrigger>
                    <SelectContent>
                      <SelectItem value="0">Normal (0)</SelectItem>
                      <SelectItem value="1">ST-T wave abnormality (1)</SelectItem>
                      <SelectItem value="2">Left ventricular hypertrophy (2)</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="thalach">Max Heart Rate Achieved</Label>
                  <Input id="thalach" name="thalach" type="number" required placeholder="e.g. 150" value={formData.thalach} onChange={handleChange} />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="exang">Exercise Induced Angina</Label>
                  <Select value={formData.exang} onValueChange={(v) => handleSelectChange('exang', v)}>
                    <SelectTrigger><SelectValue placeholder="Select status" /></SelectTrigger>
                    <SelectContent>
                      <SelectItem value="1">Yes</SelectItem>
                      <SelectItem value="0">No</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="oldpeak">ST Depression Peak</Label>
                  <Input id="oldpeak" name="oldpeak" type="number" step="0.1" required placeholder="e.g. 1.0" value={formData.oldpeak} onChange={handleChange} />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="slope">Slope of Peak Exercise ST</Label>
                  <Select value={formData.slope} onValueChange={(v) => handleSelectChange('slope', v)}>
                    <SelectTrigger><SelectValue placeholder="Select slope" /></SelectTrigger>
                    <SelectContent>
                      <SelectItem value="0">Upsloping (0)</SelectItem>
                      <SelectItem value="1">Flat (1)</SelectItem>
                      <SelectItem value="2">Downsloping (2)</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="ca">Major Vessels Colored by Flourosopy</Label>
                  <Select value={formData.ca} onValueChange={(v) => handleSelectChange('ca', v)}>
                    <SelectTrigger><SelectValue placeholder="Select vessels (0-3)" /></SelectTrigger>
                    <SelectContent>
                      <SelectItem value="0">0</SelectItem>
                      <SelectItem value="1">1</SelectItem>
                      <SelectItem value="2">2</SelectItem>
                      <SelectItem value="3">3</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                
                <div className="space-y-2">
                  <Label htmlFor="thal">Thalassemia</Label>
                  <Select value={formData.thal} onValueChange={(v) => handleSelectChange('thal', v)}>
                    <SelectTrigger><SelectValue placeholder="Select type" /></SelectTrigger>
                    <SelectContent>
                      <SelectItem value="1">Normal (1)</SelectItem>
                      <SelectItem value="2">Fixed Defect (2)</SelectItem>
                      <SelectItem value="3">Reversable Defect (3)</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              </div>

              <div className="pt-4 border-t flex justify-end">
                <Button type="submit" disabled={loading} className="w-full md:w-auto bg-red-600 hover:bg-red-700">
                  {loading ? (
                    <><Loader2 className="mr-2 h-4 w-4 animate-spin" /> Analyzing data...</>
                  ) : (
                    "Run Neural Network Prediction"
                  )}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>

        <div>
          <Card className="sticky top-6 shadow-xl bg-gradient-to-br from-slate-50 to-slate-100 dark:from-slate-900 dark:to-slate-950">
            <CardHeader>
              <CardTitle>Analysis Results</CardTitle>
              <CardDescription>Model confidence and risk level</CardDescription>
            </CardHeader>
            <CardContent>
              {error && (
                <div className="bg-red-50 text-red-600 p-4 rounded-md flex items-start text-sm border border-red-200">
                  <AlertCircle className="h-5 w-5 mr-2 flex-shrink-0 mt-0.5" />
                  <p>{error}</p>
                </div>
              )}
              
              {!result && !error && !loading && (
                <div className="text-center py-10 text-muted-foreground flex flex-col items-center">
                  <ActivitySquare className="h-12 w-12 mb-3 opacity-20" />
                  <p className="text-sm">Submit your metrics to see the AI prediction.</p>
                </div>
              )}

              {result && !error && (
                <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
                  <div className="text-center">
                    <div className={`inline-flex items-center justify-center p-3 rounded-full mb-3 shadow-md
                      ${result.prediction === 1 ? 'bg-red-100 text-red-600' : 'bg-green-100 text-green-600'}`}>
                      <ActivitySquare className="h-8 w-8" />
                    </div>
                    <h3 className="text-2xl font-bold tracking-tight mb-1">
                      {result.prediction === 1 ? 'Elevated Risk' : 'Low Risk'}
                    </h3>
                    <p className="text-sm text-muted-foreground">
                      Based on standard physiological indicators.
                    </p>
                  </div>

                  <div className="space-y-2">
                    <div className="flex justify-between text-sm font-medium">
                      <span>Model Confidence</span>
                      <span>{(result.probability * 100).toFixed(1)}%</span>
                    </div>
                    <div className="h-3 w-full bg-slate-200 rounded-full overflow-hidden">
                      <div 
                        className={`h-full rounded-full transition-all duration-1000 ease-out
                          ${result.prediction === 1 ? 'bg-red-500' : 'bg-green-500'}`}
                        style={{ width: `${result.probability * 100}%` }}
                      ></div>
                    </div>
                  </div>

                  <div className="bg-slate-50 dark:bg-slate-900 p-4 rounded-lg text-sm border text-muted-foreground">
                    <strong>Note:</strong> This prediction is generated by an experimental Deep Learning model trained on historical data. It is for informational purposes only and does not constitute medical advice.
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
