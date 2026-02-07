import React, { useState } from 'react';
import { motion } from 'framer-motion';
import axios from 'axios';

const MedicalPrediction = () => {
  const [formData, setFormData] = useState({
    temperature: 37.0,
    bp_systolic: 120,
    bp_diastolic: 80,
    heart_rate: 75,
    has_fever: 0,
    has_cough: 0,
    has_body_ache: 0,
    has_headache: 0,
    has_fatigue: 0,
    has_rash: 0,
    has_pain: 0,
    symptom_count: 0,
    age: '',
    sex: ''
  });

  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [modelStatus, setModelStatus] = useState(null);

  // Check model status on component mount
  React.useEffect(() => {
    checkModelStatus();
  }, []);

  const checkModelStatus = async () => {
    try {
      const response = await axios.get('http://localhost:8000/api/v1/medical-prediction/model-status');
      setModelStatus(response.data);
    } catch (err) {
      console.error('Failed to check model status:', err);
    }
  };

  const handleInputChange = (e) => {
    const { name, value, type } = e.target;
    
    let newValue = type === 'number' ? parseFloat(value) || 0 : value;
    
    const newFormData = {
      ...formData,
      [name]: newValue
    };

    // Auto-calculate symptom count
    if (name.startsWith('has_')) {
      const symptoms = [
        'has_fever', 'has_cough', 'has_body_ache', 
        'has_headache', 'has_fatigue', 'has_rash', 'has_pain'
      ];
      const count = symptoms.reduce((acc, symptom) => {
        return acc + (parseInt(newFormData[symptom]) || 0);
      }, 0);
      newFormData.symptom_count = count;
    }

    // Auto-set fever based on temperature
    if (name === 'temperature' && newValue >= 37.5) {
      newFormData.has_fever = 1;
    }

    setFormData(newFormData);
  };

  const handleSymptomToggle = (symptom) => {
    handleInputChange({
      target: {
        name: symptom,
        value: formData[symptom] === 1 ? 0 : 1,
        type: 'number'
      }
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setPrediction(null);

    try {
      const response = await axios.post(
        'http://localhost:8000/api/v1/medical-prediction/predict',
        formData
      );
      setPrediction(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Prediction failed. Please check if models are trained.');
    } finally {
      setLoading(false);
    }
  };

  const getRiskColor = (risk) => {
    if (risk.startsWith('HIGH')) return 'text-red-400';
    if (risk.startsWith('MEDIUM-HIGH')) return 'text-orange-400';
    if (risk.startsWith('MEDIUM')) return 'text-yellow-400';
    return 'text-green-400';
  };

  const getConfidenceColor = (confidence) => {
    if (confidence >= 0.8) return 'text-green-400';
    if (confidence >= 0.6) return 'text-yellow-400';
    return 'text-orange-400';
  };

  return (
    <div className="h-full overflow-y-auto px-6 py-8">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="max-w-6xl mx-auto"
      >
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-white mb-2">
            🤖 AI Medical Prediction
          </h1>
          <p className="text-white/70">
            Advanced ML-based disease and treatment prediction system
          </p>
          
          {modelStatus && (
            <div className={`mt-4 p-4 rounded-lg ${modelStatus.loaded ? 'bg-green-500/10 border border-green-500/20' : 'bg-red-500/10 border border-red-500/20'}`}>
              <p className={`text-sm ${modelStatus.loaded ? 'text-green-400' : 'text-red-400'}`}>
                {modelStatus.loaded ? '✅ ML Models Loaded - Ready for Predictions' : '❌ Models Not Loaded - Train models first'}
              </p>
              {modelStatus.loaded && (
                <div className="mt-2 text-xs text-white/50">
                  Disease: {modelStatus.models?.disease_model} | Medicine: {modelStatus.models?.medicine_model}
                </div>
              )}
            </div>
          )}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8" style={{ overflow: 'visible', position: 'relative' }}>
          {/* Input Form */}
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.2 }}
            className="bg-white/5 border border-white/10 rounded-2xl p-6"
            style={{ overflow: 'visible', position: 'static', isolation: 'auto' }}
          >
            <h2 className="text-2xl font-bold text-white mb-6">📋 Patient Information</h2>
            
            <form onSubmit={handleSubmit} className="space-y-6" style={{ overflow: 'visible' }}>
              {/* Vitals */}
              <div className="space-y-4">
                <h3 className="text-lg font-semibold text-white/90">Vital Signs</h3>
                
                <div>
                  <label className="block text-sm text-white/70 mb-2">
                    🌡️ Temperature (°C): {formData.temperature}
                  </label>
                  <input
                    type="range"
                    name="temperature"
                    min="35"
                    max="42"
                    step="0.1"
                    value={formData.temperature}
                    onChange={handleInputChange}
                    className="w-full h-2 bg-white/10 rounded-lg appearance-none cursor-pointer"
                  />
                  <div className="flex justify-between text-xs text-white/50 mt-1">
                    <span>35°C</span>
                    <span className={formData.temperature >= 37.5 ? 'text-red-400 font-bold' : ''}>
                      {formData.temperature >= 37.5 ? 'FEVER' : 'Normal'}
                    </span>
                    <span>42°C</span>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm text-white/70 mb-2">Systolic BP</label>
                    <input
                      type="number"
                      name="bp_systolic"
                      value={formData.bp_systolic}
                      onChange={handleInputChange}
                      className="w-full bg-white/5 border border-white/10 rounded-lg px-3 py-2 text-white"
                      min="70"
                      max="200"
                    />
                  </div>
                  <div>
                    <label className="block text-sm text-white/70 mb-2">Diastolic BP</label>
                    <input
                      type="number"
                      name="bp_diastolic"
                      value={formData.bp_diastolic}
                      onChange={handleInputChange}
                      className="w-full bg-white/5 border border-white/10 rounded-lg px-3 py-2 text-white"
                      min="40"
                      max="130"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-sm text-white/70 mb-2">
                    ❤️ Heart Rate (BPM): {formData.heart_rate}
                  </label>
                  <input
                    type="range"
                    name="heart_rate"
                    min="40"
                    max="180"
                    value={formData.heart_rate}
                    onChange={handleInputChange}
                    className="w-full h-2 bg-white/10 rounded-lg appearance-none cursor-pointer"
                  />
                  <div className="flex justify-between text-xs text-white/50 mt-1">
                    <span>40</span>
                    <span>180</span>
                  </div>
                </div>
              </div>

              {/* Symptoms */}
              <div className="space-y-4">
                <h3 className="text-lg font-semibold text-white/90">
                  Symptoms ({formData.symptom_count} selected)
                </h3>
                
                <div className="grid grid-cols-2 gap-3">
                  {[
                    { key: 'has_fever', label: '🔥 Fever', icon: '🔥' },
                    { key: 'has_cough', label: '🤧 Cough', icon: '🤧' },
                    { key: 'has_body_ache', label: '💪 Body Ache', icon: '💪' },
                    { key: 'has_headache', label: '🧠 Headache', icon: '🧠' },
                    { key: 'has_fatigue', label: '😴 Fatigue', icon: '😴' },
                    { key: 'has_rash', label: '🔴 Rash', icon: '🔴' },
                    { key: 'has_pain', label: '⚠️ Pain', icon: '⚠️' }
                  ].map(symptom => (
                    <button
                      key={symptom.key}
                      type="button"
                      onClick={() => handleSymptomToggle(symptom.key)}
                      className={`px-4 py-3 rounded-lg text-sm font-medium transition-all ${
                        formData[symptom.key] === 1
                          ? 'bg-purple-500 text-white shadow-lg shadow-purple-500/50'
                          : 'bg-white/5 text-white/70 hover:bg-white/10'
                      }`}
                    >
                      {symptom.icon} {symptom.label.split(' ')[1]}
                    </button>
                  ))}
                </div>
              </div>

              {/* Optional Info */}
              <div className="space-y-4">
                <h3 className="text-lg font-semibold text-white/90">Optional Details</h3>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm text-white/70 mb-2">Age</label>
                    <input
                      type="number"
                      name="age"
                      value={formData.age}
                      onChange={handleInputChange}
                      placeholder="Optional"
                      className="w-full bg-white/5 border border-white/10 rounded-lg px-3 py-2 text-white placeholder-white/30"
                    />
                  </div>
                  <div style={{ position: 'relative', zIndex: 9999, isolation: 'isolate' }}>
                    <label className="block text-sm text-white/70 mb-2">Sex</label>
                    <select
                      name="sex"
                      value={formData.sex}
                      onChange={handleInputChange}
                      className="w-full bg-white/5 border border-white/10 rounded-lg px-3 py-2 text-white cursor-pointer"
                      style={{ position: 'relative', zIndex: 9999 }}
                    >
                      <option value="" className="bg-gray-800 text-white">Select</option>
                      <option value="male" className="bg-gray-800 text-white">Male</option>
                      <option value="female" className="bg-gray-800 text-white">Female</option>
                      <option value="others" className="bg-gray-800 text-white">Others</option>
                    </select>
                  </div>
                </div>
              </div>

              {/* Submit Button */}
              <button
                type="submit"
                disabled={loading || !modelStatus?.loaded}
                className={`w-full py-4 rounded-xl font-bold text-lg transition-all ${
                  loading || !modelStatus?.loaded
                    ? 'bg-gray-500 cursor-not-allowed'
                    : 'bg-gradient-to-r from-purple-500 to-pink-500 hover:shadow-lg hover:shadow-purple-500/50'
                } text-white`}
              >
                {loading ? '🔄 Analyzing...' : '🤖 Get AI Prediction'}
              </button>

              {error && (
                <div className="p-4 bg-red-500/10 border border-red-500/20 rounded-lg text-red-400 text-sm">
                  ❌ {error}
                </div>
              )}
            </form>
          </motion.div>

          {/* Results */}
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.4 }}
            className="bg-white/5 backdrop-blur-lg border border-white/10 rounded-2xl p-6"
          >
            <h2 className="text-2xl font-bold text-white mb-6">📊 Prediction Results</h2>
            
            {!prediction && !loading && (
              <div className="flex items-center justify-center h-[500px] text-white/50">
                <div className="text-center">
                  <div className="text-6xl mb-4">🔮</div>
                  <p>Enter patient information and click predict</p>
                </div>
              </div>
            )}

            {loading && (
              <div className="flex items-center justify-center h-[500px]">
                <div className="text-center">
                  <div className="animate-spin text-6xl mb-4">🔄</div>
                  <p className="text-white/70">Analyzing with AI models...</p>
                </div>
              </div>
            )}

            {prediction && (
              <div className="space-y-6 overflow-y-auto max-h-[600px] pr-2">
                {/* Primary Prediction */}
                <div className="bg-gradient-to-r from-purple-500/20 to-pink-500/20 border border-purple-500/30 rounded-xl p-6">
                  <h3 className="text-xl font-bold text-white mb-4">🎯 Primary Diagnosis</h3>
                  
                  <div className="space-y-3">
                    <div>
                      <p className="text-white/70 text-sm mb-1">Disease</p>
                      <p className="text-2xl font-bold text-white">
                        {prediction.primary_prediction.disease}
                      </p>
                      <p className={`text-sm ${getConfidenceColor(prediction.primary_prediction.disease_confidence)}`}>
                        Confidence: {(prediction.primary_prediction.disease_confidence * 100).toFixed(1)}%
                      </p>
                    </div>

                    <div className="pt-4 border-t border-white/10">
                      <p className="text-white/70 text-sm mb-1">Recommended Medicine</p>
                      <p className="text-xl font-bold text-white">
                        {prediction.primary_prediction.medicine}
                      </p>
                      <p className={`text-sm ${getConfidenceColor(prediction.primary_prediction.medicine_confidence)}`}>
                        Confidence: {(prediction.primary_prediction.medicine_confidence * 100).toFixed(1)}%
                      </p>
                    </div>

                    <div className="pt-4 border-t border-white/10">
                      <p className="text-white/70 text-sm mb-1">Dosage</p>
                      <p className="text-lg text-white">
                        {prediction.primary_prediction.dosage}
                      </p>
                    </div>
                  </div>
                </div>

                {/* Risk Level */}
                <div className="bg-white/5 border border-white/10 rounded-xl p-4">
                  <p className="text-white/70 text-sm mb-2">Risk Level</p>
                  <p className={`text-lg font-bold ${getRiskColor(prediction.risk_level)}`}>
                    {prediction.risk_level}
                  </p>
                </div>

                {/* Alternative Diagnoses */}
                <div className="bg-white/5 border border-white/10 rounded-xl p-4">
                  <h4 className="text-white font-semibold mb-3">Alternative Diagnoses</h4>
                  <div className="space-y-2">
                    {prediction.alternative_diagnoses.slice(0, 3).map((alt, idx) => (
                      <div key={idx} className="flex justify-between items-center text-sm">
                        <span className="text-white/80">{alt.disease}</span>
                        <span className="text-white/50">{(alt.confidence * 100).toFixed(1)}%</span>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Recommendations */}
                <div className="bg-white/5 border border-white/10 rounded-xl p-4">
                  <h4 className="text-white font-semibold mb-3">📋 Recommendations</h4>
                  <ul className="space-y-2">
                    {prediction.recommendations.map((rec, idx) => (
                      <li key={idx} className="text-sm text-white/80 flex items-start">
                        <span className="mr-2">•</span>
                        <span>{rec}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                {/* Warning */}
                <div className="bg-yellow-500/10 border border-yellow-500/30 rounded-xl p-4">
                  <p className="text-yellow-400 text-sm">
                    {prediction.warning}
                  </p>
                </div>

                {/* Model Info */}
                {prediction.model_info && (
                  <div className="bg-white/5 border border-white/10 rounded-xl p-4 text-xs text-white/50">
                    <p>Model: {prediction.model_info.algorithm} | Version: {prediction.model_info.version}</p>
                    <p>Disease Accuracy: {prediction.model_info.disease_accuracy} | Medicine: {prediction.model_info.medicine_accuracy}</p>
                  </div>
                )}
              </div>
            )}
          </motion.div>
        </div>
      </motion.div>
    </div>
  );
};

export default MedicalPrediction;
