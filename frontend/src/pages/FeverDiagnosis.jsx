// Fever Diagnosis Component - Interactive doctor-like consultation
import { useState } from 'react';
import axios from 'axios';
import { motion, AnimatePresence } from 'framer-motion';

const API_BASE_URL = 'http://localhost:8000';

function FeverDiagnosis() {
  const [sessionId] = useState(() => `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`);
  const [started, setStarted] = useState(false);
  const [currentQuestion, setCurrentQuestion] = useState('');
  const [options, setOptions] = useState([]);
  const [questionType, setQuestionType] = useState('');
  const [userResponse, setUserResponse] = useState('');
  const [selectedOptions, setSelectedOptions] = useState([]);
  const [currentStep, setCurrentStep] = useState(0);
  const [totalSteps, setTotalSteps] = useState(7);
  const [diagnosis, setDiagnosis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [conversationHistory, setConversationHistory] = useState([]);

  const startDiagnosis = async () => {
    setLoading(true);
    try {
      const response = await axios.post(`${API_BASE_URL}/api/v1/fever/diagnose`, {
        session_id: sessionId,
        start_new: true
      });

      setCurrentQuestion(response.data.question);
      setOptions(response.data.options || []);
      setQuestionType(response.data.question_type);
      setCurrentStep(response.data.current_step);
      setTotalSteps(response.data.total_steps);
      setStarted(true);
      setConversationHistory([{ type: 'question', text: response.data.question }]);
    } catch (error) {
      console.error('Error starting diagnosis:', error);
      alert('Failed to start diagnosis. Please ensure the backend is running.');
    }
    setLoading(false);
  };

  const submitAnswer = async () => {
    if (!userResponse && selectedOptions.length === 0) {
      alert('Please provide an answer');
      return;
    }

    const answer = questionType === 'multiple' ? selectedOptions.join(', ') : userResponse;
    
    // Add user's answer to history
    setConversationHistory(prev => [...prev, { type: 'answer', text: answer }]);
    
    setLoading(true);
    try {
      const response = await axios.post(`${API_BASE_URL}/api/v1/fever/diagnose`, {
        session_id: sessionId,
        user_response: answer
      });

      if (response.data.completed) {
        setDiagnosis(response.data.diagnosis);
      } else {
        setCurrentQuestion(response.data.question);
        setOptions(response.data.options || []);
        setQuestionType(response.data.question_type);
        setCurrentStep(response.data.current_step);
        setConversationHistory(prev => [...prev, { type: 'question', text: response.data.question }]);
      }

      // Reset input
      setUserResponse('');
      setSelectedOptions([]);
    } catch (error) {
      console.error('Error submitting answer:', error);
      alert('Failed to submit answer. Please try again.');
    }
    setLoading(false);
  };

  const handleOptionToggle = (option) => {
    if (questionType === 'multiple') {
      setSelectedOptions(prev =>
        prev.includes(option) ? prev.filter(o => o !== option) : [...prev, option]
      );
    } else {
      setUserResponse(option);
    }
  };

  const resetDiagnosis = () => {
    setStarted(false);
    setCurrentQuestion('');
    setOptions([]);
    setUserResponse('');
    setSelectedOptions([]);
    setDiagnosis(null);
    setConversationHistory([]);
    setCurrentStep(0);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-bg-dark via-bg-navy to-bg-dark p-6">
      <div className="mx-auto max-w-4xl">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8 text-center"
        >
          <h1 className="mb-2 text-4xl font-bold text-white">🌡️ Fever Diagnosis</h1>
          <p className="text-white/70">Interactive consultation like a real doctor</p>
        </motion.div>

        {/* Main Content */}
        <div className="rounded-3xl border border-white/10 bg-white/5 p-8 backdrop-blur-xl">
          {!started && !diagnosis && (
            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              className="text-center"
            >
              <div className="mb-6 text-6xl">🏥</div>
              <h2 className="mb-4 text-2xl font-bold text-white">Welcome to Fever Diagnosis</h2>
              <p className="mb-8 text-white/70">
                I'll ask you a series of questions about your symptoms, just like a doctor would during a consultation.
                Based on your answers, I'll provide a preliminary diagnosis and recommendations.
              </p>
              <button
                onClick={startDiagnosis}
                disabled={loading}
                className="rounded-full bg-primary px-8 py-4 font-semibold text-bg-dark transition hover:bg-primary/90 disabled:opacity-50"
              >
                {loading ? 'Starting...' : 'Start Diagnosis'}
              </button>
            </motion.div>
          )}

          {started && !diagnosis && (
            <div className="flex flex-col h-full max-h-[calc(100vh-300px)]">
              {/* Progress Bar */}
              <div className="mb-6 flex-shrink-0">
                <div className="mb-2 flex justify-between text-sm text-white/70">
                  <span>Question {currentStep} of {totalSteps}</span>
                  <span>{Math.round((currentStep / totalSteps) * 100)}% Complete</span>
                </div>
                <div className="h-2 rounded-full bg-white/10">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${(currentStep / totalSteps) * 100}%` }}
                    className="h-full rounded-full bg-primary"
                  />
                </div>
              </div>

              {/* Scrollable Content Area */}
              <div className="flex-1 overflow-y-auto mb-6 space-y-6 pr-2">
                {/* Conversation History */}
                <div className="space-y-4">
                <AnimatePresence>
                  {conversationHistory.map((item, index) => (
                    <motion.div
                      key={index}
                      initial={{ opacity: 0, x: item.type === 'question' ? -20 : 20 }}
                      animate={{ opacity: 1, x: 0 }}
                      className={`flex ${item.type === 'answer' ? 'justify-end' : 'justify-start'}`}
                    >
                      <div
                        className={`max-w-[80%] rounded-2xl px-4 py-3 ${
                          item.type === 'question'
                            ? 'bg-white/10 text-white'
                            : 'bg-primary text-bg-dark'
                        }`}
                      >
                        {item.type === 'question' && <span className="mr-2">👨‍⚕️</span>}
                        {item.text}
                      </div>
                    </motion.div>
                  ))}
                </AnimatePresence>
                </div>

                {/* Current Question */}
                <motion.div
                  key={currentQuestion}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                >
                  <h3 className="mb-4 text-xl font-semibold text-white">{currentQuestion}</h3>

                  {/* Options */}
                  {options && options.length > 0 && (
                    <div className="mb-4 space-y-2">
                    {options.map((option, index) => (
                      <button
                        key={index}
                        onClick={() => handleOptionToggle(option)}
                        className={`w-full rounded-xl border-2 px-4 py-3 text-left transition ${
                          (questionType === 'multiple' ? selectedOptions.includes(option) : userResponse === option)
                            ? 'border-primary bg-primary/20 text-white'
                            : 'border-white/10 bg-white/5 text-white/70 hover:border-white/20 hover:text-white'
                        }`}
                      >
                        {option}
                      </button>
                    ))}
                  </div>
                )}

                {/* Text Input */}
                {(!options || options.length === 0 || questionType === 'text') && (
                  <input
                    type="text"
                    value={userResponse}
                    onChange={(e) => setUserResponse(e.target.value)}
                    onKeyPress={(e) => e.key === 'Enter' && submitAnswer()}
                    placeholder="Type your answer here..."
                    className="w-full rounded-xl border border-white/10 bg-white/5 px-4 py-3 text-white placeholder-white/40 focus:border-primary focus:outline-none"
                  />
                )}
                </motion.div>
              </div>

              {/* Submit Buttons - Fixed at bottom */}
              <div className="flex gap-4 flex-shrink-0 pt-4 border-t border-white/10">
                <button
                  onClick={submitAnswer}
                  disabled={loading || (!userResponse && selectedOptions.length === 0)}
                  className="flex-1 rounded-full bg-primary px-6 py-3 font-semibold text-bg-dark transition hover:bg-primary/90 disabled:opacity-50"
                >
                  {loading ? 'Processing...' : 'Next'}
                </button>
                <button
                  onClick={resetDiagnosis}
                  className="rounded-full border border-white/20 px-6 py-3 font-semibold text-white transition hover:bg-white/5"
                >
                  Cancel
                </button>
              </div>
            </div>
          )}

          {diagnosis && (
            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              className="flex flex-col h-full max-h-[calc(100vh-300px)]"
            >
              <div className="text-center flex-shrink-0">
                <div className="mb-4 text-6xl">📋</div>
                <h2 className="mb-2 text-3xl font-bold text-white">Diagnosis Complete</h2>
                <p className="text-white/70">Based on your symptoms and answers</p>
              </div>

              {/* Diagnosis Details - Scrollable */}
              <div className="space-y-4 overflow-y-auto flex-1 mt-6 pr-2">
                {/* Condition */}
                <div className="rounded-xl bg-white/10 p-4">
                  <h3 className="mb-2 text-lg font-semibold text-primary">Possible Condition</h3>
                  <p className="text-2xl font-bold text-white">{diagnosis.condition}</p>
                  <p className="mt-1 text-white/70">Severity: <span className="font-semibold">{diagnosis.severity}</span></p>
                  <p className="text-white/70">Expected Duration: {diagnosis.expected_duration}</p>
                </div>

                {/* Urgent Care Warning */}
                {diagnosis.urgent_care && (
                  <div className="rounded-xl bg-danger/20 border-2 border-danger p-4">
                    <p className="font-semibold text-white">{diagnosis.urgent_care}</p>
                  </div>
                )}

                {/* Medicines */}
                <div className="rounded-xl bg-white/10 p-4">
                  <h3 className="mb-3 text-lg font-semibold text-primary">💊 Recommended Medicines</h3>
                  <div className="space-y-2">
                    {diagnosis.medicines.map((medicine, index) => (
                      <div key={index} className="rounded-lg bg-white/5 p-3">
                        <p className="font-semibold text-white">{medicine.name}</p>
                        <p className="text-sm text-white/70">Dosage: {medicine.dosage}</p>
                        {medicine.prescription && (
                          <p className="text-sm text-warning">⚠️ Requires prescription</p>
                        )}
                      </div>
                    ))}
                  </div>
                </div>

                {/* Home Remedies */}
                <div className="rounded-xl bg-white/10 p-4">
                  <h3 className="mb-3 text-lg font-semibold text-primary">🏠 Home Remedies</h3>
                  <ul className="space-y-2">
                    {diagnosis.home_remedies.map((remedy, index) => (
                      <li key={index} className="flex items-start gap-2 text-white/80">
                        <span className="text-success">✓</span>
                        <span>{remedy}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                {/* Doctor Consultation */}
                <div className="rounded-xl bg-primary/10 border-2 border-primary p-4">
                  <h3 className="mb-3 text-lg font-semibold text-primary">👨‍⚕️ Doctor Consultation</h3>
                  <p className="whitespace-pre-line text-white/90">{diagnosis.doctor_consultation}</p>
                </div>

                {/* Disclaimer */}
                <div className="rounded-xl bg-warning/10 border border-warning/30 p-4">
                  <p className="text-sm text-white/90">{diagnosis.disclaimer}</p>
                </div>
              </div>

              {/* Actions - Fixed at bottom */}
              <div className="flex gap-4 flex-shrink-0 pt-4 border-t border-white/10 mt-4">
                <button
                  onClick={resetDiagnosis}
                  className="flex-1 rounded-full bg-primary px-6 py-3 font-semibold text-bg-dark transition hover:bg-primary/90"
                >
                  Start New Diagnosis
                </button>
              </div>
            </motion.div>
          )}
        </div>
      </div>
    </div>
  );
}

export default FeverDiagnosis;
