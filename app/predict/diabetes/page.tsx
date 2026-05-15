"use client";

import { useState } from "react";
import { predictDisease } from "@/lib/api";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { AlertCircle, Loader2, Target } from "lucide-react";

export default function DiabetesPredictPage() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const [gender, setGender] = useState("Male");

  const [formData, setFormData] = useState({
    pregnancies: "0",
    glucose: "",
    blood_pressure: "",
    skin_thickness: "",
    insulin: "0",
    bmi: "",
    diabetes_pedigree: "",
    age: ""
  });

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      // API expects all values as numbers
      const payload = {
        pregnancies: gender === "Male" ? 0 : Number(formData.pregnancies),
        glucose: Number(formData.glucose),
        blood_pressure: Number(formData.blood_pressure),
        skin_thickness: Number(formData.skin_thickness),
        insulin: Number(formData.insulin),
        bmi: Number(formData.bmi),
        diabetes_pedigree: Number(formData.diabetes_pedigree),
        age: Number(formData.age),
      };

      const res = await predictDisease('diabetes', payload);
      setResult(res);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Prediction service error. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container py-10 max-w-4xl mx-auto">
      <div className="mb-8 flex flex-col items-center text-center">
        <div className="h-16 w-16 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center mb-4">
          <Target className="h-8 w-8" />
        </div>
        <h1 className="text-4xl font-extrabold tracking-tight lg:text-5xl mb-2">Diabetes Risk Analysis</h1>
        <p className="text-muted-foreground text-lg max-w-2xl">
          Enter clinical measurements below, and our pre-trained Random Forest model will assess your diabetes risk.
        </p>
      </div>

      <div className="grid md:grid-cols-3 gap-6">
        <Card className="md:col-span-2 shadow-lg border-t-4 border-t-blue-500">
          <CardHeader>
            <CardTitle>Clinical Data Input</CardTitle>
            <CardDescription>All fields are required for the most accurate evaluation.</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="gender">Gender</Label>
                  <Select value={gender} onValueChange={setGender}>
                    <SelectTrigger><SelectValue placeholder="Select gender" /></SelectTrigger>
                    <SelectContent>
                      <SelectItem value="Male">Male</SelectItem>
                      <SelectItem value="Female">Female</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                {gender === "Female" && (
                  <div className="space-y-2">
                    <Label htmlFor="pregnancies">Number of Pregnancies</Label>
                    <Input type="number" id="pregnancies" name="pregnancies" required min="0" value={formData.pregnancies} onChange={handleChange} />
                  </div>
                )}

                <div className="space-y-2">
                  <Label htmlFor="glucose">Glucose Level</Label>
                  <Input type="number" id="glucose" name="glucose" required placeholder="e.g. 110" value={formData.glucose} onChange={handleChange} />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="blood_pressure">Blood Pressure (mm Hg)</Label>
                  <Input type="number" id="blood_pressure" name="blood_pressure" required placeholder="e.g. 70" value={formData.blood_pressure} onChange={handleChange} />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="skin_thickness">Skin Thickness (mm)</Label>
                  <Input type="number" id="skin_thickness" name="skin_thickness" required placeholder="e.g. 20" value={formData.skin_thickness} onChange={handleChange} />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="insulin">Insulin (mu U/ml)</Label>
                  <Input type="number" id="insulin" name="insulin" required placeholder="e.g. 79" value={formData.insulin} onChange={handleChange} />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="bmi">BMI</Label>
                  <Input type="number" step="0.1" id="bmi" name="bmi" required placeholder="e.g. 28.1" value={formData.bmi} onChange={handleChange} />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="diabetes_pedigree">Diabetes Pedigree Function</Label>
                  <Input type="number" step="0.001" id="diabetes_pedigree" name="diabetes_pedigree" required placeholder="e.g. 0.627" value={formData.diabetes_pedigree} onChange={handleChange} />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="age">Age</Label>
                  <Input type="number" id="age" name="age" required placeholder="e.g. 30" value={formData.age} onChange={handleChange} />
                </div>

              </div>

              <div className="pt-4 border-t flex justify-end">
                <Button type="submit" disabled={loading} className="w-full md:w-auto bg-blue-600 hover:bg-blue-700">
                  {loading ? (
                    <><Loader2 className="mr-2 h-4 w-4 animate-spin" /> Processing...</>
                  ) : (
                    "Run Random Forest Model"
                  )}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>

        {/* Results Sidebar */}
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
                  <Target className="h-12 w-12 mb-3 opacity-20" />
                  <p className="text-sm">Submit clinical data to view prediction.</p>
                </div>
              )}

              {result && !error && (
                <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
                  <div className="text-center">
                    <div className={`inline-flex items-center justify-center p-3 rounded-full mb-3 shadow-md
                      ${result.prediction === 1 ? 'bg-red-100 text-red-600' : 'bg-green-100 text-green-600'}`}>
                      <Target className="h-8 w-8" />
                    </div>
                    <h3 className="text-2xl font-bold tracking-tight mb-1">
                      {result.prediction === 1 ? 'High Risk' : 'Low Risk'}
                    </h3>
                    <p className="text-sm text-muted-foreground">
                      Based on current physiological data.
                    </p>
                  </div>

                  <div className="space-y-2">
                    <div className="flex justify-between text-sm font-medium">
                      <span>Model Probability Score</span>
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
                    <strong>Note:</strong> This prediction is generated by a Machine Learning model. It is not professional medical advice. Always consult a healthcare professional.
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
