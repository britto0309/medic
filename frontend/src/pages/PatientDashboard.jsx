import React, { useState } from 'react';
import { motion } from 'framer-motion';

// FAKE DATA FOR DASHBOARD DEMO
const PATIENT_DATA = {
  name: "Ravi Kumar",
  email: "ravi.kumar@gmail.com",
  patientId: "MED-10234",
  verified: true,
  conditions: {
    bloodPressure: true,
    bloodSugar: true
  },
  healthStatus: {
    bp: { status: "Stable", value: "120/80", color: "green" },
    sugar: { status: "Pending", value: "---", color: "yellow" }
  },
  checkups: {
    lastCheckup: "05 Feb 2026",
    nextCheckup: "07 Mar 2026",
    checkupTime: "10:30 AM",
    daysUntilNext: 28
  },
  reports: [
    { id: 1, type: "BP Report", status: "Normal", date: "05 Feb 2026", icon: "❤️" },
    { id: 2, type: "Sugar Report", status: "Pending", date: "---", icon: "🩸" },
    { id: 3, type: "Lab Results", status: "Uploaded", date: "03 Feb 2026", icon: "🔬" }
  ],
  notifications: [
    { id: 1, text: "Upcoming BP & Sugar checkup on 07 Mar 2026", type: "reminder" },
    { id: 2, text: "Reminder will be sent via email at 9:00 AM", type: "info" }
  ]
};

const PatientDashboard = () => {
  const [showMissedAlert, setShowMissedAlert] = useState(false);

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-purple-900 to-gray-900 p-6">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        className="mb-8"
      >
        <h1 className="text-4xl font-bold text-white mb-2">
          🏥 Patient Dashboard
        </h1>
        <p className="text-white/60">Comprehensive health monitoring & checkup tracking</p>
      </motion.div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* LEFT COLUMN */}
        <div className="lg:col-span-2 space-y-6">
          {/* 1️⃣ TOP PROFILE CARD */}
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.1 }}
            className="bg-white/10 backdrop-blur-lg border border-white/20 rounded-2xl p-6"
          >
            <div className="flex items-start justify-between">
              <div className="flex items-center space-x-4">
                <div className="w-20 h-20 rounded-full bg-gradient-to-br from-purple-500 to-pink-500 flex items-center justify-center text-3xl font-bold text-white">
                  {PATIENT_DATA.name.split(' ').map(n => n[0]).join('')}
                </div>
                <div>
                  <h2 className="text-2xl font-bold text-white flex items-center gap-2">
                    {PATIENT_DATA.name}
                    {PATIENT_DATA.verified && (
                      <span className="text-green-400 text-xl" title="Verified Account">✓</span>
                    )}
                  </h2>
                  <p className="text-white/70">{PATIENT_DATA.email}</p>
                  <p className="text-purple-400 font-mono text-sm mt-1">
                    ID: {PATIENT_DATA.patientId}
                  </p>
                </div>
              </div>
              <div className="bg-green-500/20 border border-green-500/30 rounded-lg px-4 py-2">
                <p className="text-green-400 text-sm font-semibold">Active Patient</p>
              </div>
            </div>

            {/* Conditions Pills */}
            <div className="flex gap-3 mt-4">
              {PATIENT_DATA.conditions.bloodPressure && (
                <span className="bg-red-500/20 border border-red-500/30 text-red-400 px-4 py-2 rounded-full text-sm font-semibold flex items-center gap-2">
                  ❤️ Blood Pressure
                </span>
              )}
              {PATIENT_DATA.conditions.bloodSugar && (
                <span className="bg-blue-500/20 border border-blue-500/30 text-blue-400 px-4 py-2 rounded-full text-sm font-semibold flex items-center gap-2">
                  🩸 Blood Sugar
                </span>
              )}
            </div>
          </motion.div>

          {/* 2️⃣ HEALTH SUMMARY CARDS */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* BP Card */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
              className="bg-white/10 backdrop-blur-lg border border-white/20 rounded-2xl p-6"
            >
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-xl font-bold text-white flex items-center gap-2">
                  ❤️ Blood Pressure
                </h3>
                <span className={`px-3 py-1 rounded-full text-xs font-semibold
                  ${PATIENT_DATA.healthStatus.bp.color === 'green' 
                    ? 'bg-green-500/20 text-green-400 border border-green-500/30' 
                    : 'bg-yellow-500/20 text-yellow-400 border border-yellow-500/30'}`}>
                  {PATIENT_DATA.healthStatus.bp.status}
                </span>
              </div>
              <div className="text-4xl font-bold text-white mb-2">
                {PATIENT_DATA.healthStatus.bp.value}
              </div>
              <p className="text-white/60 text-sm">Last recorded: {PATIENT_DATA.checkups.lastCheckup}</p>
              <div className="mt-4 h-2 bg-white/10 rounded-full overflow-hidden">
                <div className="h-full bg-gradient-to-r from-green-500 to-emerald-500 w-4/5"></div>
              </div>
            </motion.div>

            {/* Sugar Card */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
              className="bg-white/10 backdrop-blur-lg border border-white/20 rounded-2xl p-6"
            >
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-xl font-bold text-white flex items-center gap-2">
                  🩸 Blood Sugar
                </h3>
                <span className={`px-3 py-1 rounded-full text-xs font-semibold
                  ${PATIENT_DATA.healthStatus.sugar.color === 'green' 
                    ? 'bg-green-500/20 text-green-400 border border-green-500/30' 
                    : 'bg-yellow-500/20 text-yellow-400 border border-yellow-500/30'}`}>
                  {PATIENT_DATA.healthStatus.sugar.status}
                </span>
              </div>
              <div className="text-4xl font-bold text-white mb-2">
                {PATIENT_DATA.healthStatus.sugar.value}
              </div>
              <p className="text-white/60 text-sm">Awaiting test results</p>
              <div className="mt-4 h-2 bg-white/10 rounded-full overflow-hidden">
                <div className="h-full bg-gradient-to-r from-yellow-500 to-orange-500 w-2/5"></div>
              </div>
            </motion.div>
          </div>

          {/* 3️⃣ CHECKUP SCHEDULE PANEL */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
            className="bg-white/10 backdrop-blur-lg border border-white/20 rounded-2xl p-6"
          >
            <h3 className="text-xl font-bold text-white mb-4 flex items-center gap-2">
              📅 Checkup Schedule
            </h3>
            
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="bg-white/5 rounded-xl p-4 border border-white/10">
                <p className="text-white/60 text-sm mb-1">Last Checkup</p>
                <p className="text-white font-bold text-lg">{PATIENT_DATA.checkups.lastCheckup}</p>
                <p className="text-green-400 text-sm mt-1">✓ Completed</p>
              </div>
              
              <div className="bg-white/5 rounded-xl p-4 border border-white/10">
                <p className="text-white/60 text-sm mb-1">Next Checkup</p>
                <p className="text-white font-bold text-lg">{PATIENT_DATA.checkups.nextCheckup}</p>
                <p className="text-purple-400 text-sm mt-1">🕐 {PATIENT_DATA.checkups.checkupTime}</p>
              </div>
              
              <div className="bg-gradient-to-br from-purple-500/20 to-pink-500/20 rounded-xl p-4 border border-purple-500/30">
                <p className="text-white/60 text-sm mb-1">Countdown</p>
                <p className="text-white font-bold text-2xl">{PATIENT_DATA.checkups.daysUntilNext}</p>
                <p className="text-purple-300 text-sm mt-1">days remaining</p>
              </div>
            </div>

            {/* Missed Checkup Toggle Demo */}
            <div className="mt-4 flex items-center gap-3">
              <button
                onClick={() => setShowMissedAlert(!showMissedAlert)}
                className="text-white/60 text-sm hover:text-white transition-colors"
              >
                {showMissedAlert ? '🟢' : '🔴'} Toggle Missed Checkup Demo
              </button>
            </div>
          </motion.div>

          {/* 5️⃣ REPORTS SECTION */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.5 }}
            className="bg-white/10 backdrop-blur-lg border border-white/20 rounded-2xl p-6"
          >
            <h3 className="text-xl font-bold text-white mb-4 flex items-center gap-2">
              📄 Recent Reports
            </h3>
            
            <div className="space-y-3">
              {PATIENT_DATA.reports.map((report) => (
                <div
                  key={report.id}
                  className="bg-white/5 rounded-xl p-4 border border-white/10 flex items-center justify-between hover:bg-white/10 transition-colors"
                >
                  <div className="flex items-center gap-4">
                    <span className="text-3xl">{report.icon}</span>
                    <div>
                      <p className="text-white font-semibold">{report.type}</p>
                      <p className="text-white/60 text-sm">Date: {report.date}</p>
                    </div>
                  </div>
                  <span className={`px-3 py-1 rounded-full text-xs font-semibold
                    ${report.status === 'Normal' ? 'bg-green-500/20 text-green-400 border border-green-500/30' :
                      report.status === 'Pending' ? 'bg-yellow-500/20 text-yellow-400 border border-yellow-500/30' :
                      'bg-blue-500/20 text-blue-400 border border-blue-500/30'}`}>
                    {report.status}
                  </span>
                </div>
              ))}
            </div>
          </motion.div>
        </div>

        {/* RIGHT COLUMN */}
        <div className="space-y-6">
          {/* 4️⃣ DUPLICATE RECORD EXPLANATION */}
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.3 }}
            className="bg-gradient-to-br from-blue-500/20 to-cyan-500/20 backdrop-blur-lg border border-blue-500/30 rounded-2xl p-6"
          >
            <h3 className="text-lg font-bold text-white mb-3 flex items-center gap-2">
              🔒 Unique Patient Identity
            </h3>
            <div className="bg-white/10 rounded-xl p-4 mb-3">
              <p className="text-blue-300 font-mono text-sm break-all">
                {PATIENT_DATA.email}
              </p>
            </div>
            <p className="text-white/80 text-sm leading-relaxed">
              <span className="font-semibold text-green-400">✓ Duplicate Prevention:</span> This email serves as a unique identifier, ensuring no duplicate patient records can be created in the system.
            </p>
            <div className="mt-3 flex items-center gap-2 text-xs text-white/60">
              <span className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></span>
              <span>Database constraint enforced</span>
            </div>
          </motion.div>

          {/* 6️⃣ ALERT / NOTIFICATION PANEL */}
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.4 }}
            className="bg-white/10 backdrop-blur-lg border border-white/20 rounded-2xl p-6"
          >
            <h3 className="text-lg font-bold text-white mb-4 flex items-center gap-2">
              🔔 Notifications
            </h3>
            
            <div className="space-y-3">
              {PATIENT_DATA.notifications.map((notification) => (
                <div
                  key={notification.id}
                  className={`rounded-xl p-4 border
                    ${notification.type === 'reminder' 
                      ? 'bg-purple-500/10 border-purple-500/30' 
                      : 'bg-blue-500/10 border-blue-500/30'}`}
                >
                  <p className="text-white text-sm leading-relaxed">
                    {notification.text}
                  </p>
                </div>
              ))}
            </div>
          </motion.div>

          {/* MISSED CHECKUP WARNING (Conditional) */}
          {showMissedAlert && (
            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              className="bg-red-500/20 backdrop-blur-lg border border-red-500/40 rounded-2xl p-6"
            >
              <h3 className="text-lg font-bold text-red-400 mb-3 flex items-center gap-2">
                ⚠️ Missed Checkup Alert
              </h3>
              <p className="text-white/90 text-sm mb-3">
                Your scheduled checkup on <span className="font-semibold text-red-300">05 Feb 2026</span> was not completed.
              </p>
              <p className="text-white/70 text-xs mb-4">
                Please reschedule at your earliest convenience to maintain health monitoring continuity.
              </p>
              <button className="w-full bg-red-500 hover:bg-red-600 text-white font-semibold py-2 rounded-lg transition-colors">
                Schedule Now
              </button>
            </motion.div>
          )}

          {/* System Status Card */}
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.5 }}
            className="bg-white/10 backdrop-blur-lg border border-white/20 rounded-2xl p-6"
          >
            <h3 className="text-lg font-bold text-white mb-4 flex items-center gap-2">
              ⚙️ System Status
            </h3>
            
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-white/70 text-sm">Email Notifications</span>
                <span className="flex items-center gap-2 text-green-400 text-sm">
                  <span className="w-2 h-2 bg-green-400 rounded-full"></span>
                  Active
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-white/70 text-sm">Checkup Reminders</span>
                <span className="flex items-center gap-2 text-green-400 text-sm">
                  <span className="w-2 h-2 bg-green-400 rounded-full"></span>
                  Enabled
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-white/70 text-sm">Data Sync</span>
                <span className="flex items-center gap-2 text-green-400 text-sm">
                  <span className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></span>
                  Synced
                </span>
              </div>
            </div>
          </motion.div>
        </div>
      </div>

      {/* Demo Badge */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 1 }}
        className="fixed bottom-6 right-6 bg-purple-500/20 border border-purple-500/40 backdrop-blur-lg rounded-full px-4 py-2"
      >
        <p className="text-purple-300 text-xs font-semibold">
          🎭 DEMO MODE - Using Mock Data
        </p>
      </motion.div>
    </div>
  );
};

export default PatientDashboard;
