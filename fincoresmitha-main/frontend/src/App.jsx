/**
 * Main App component with routing and layout.
 */

import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { AppProvider } from './context/AppContext'

// Pages
import IncomePage from './pages/IncomePage'
import ExpensePage from './pages/ExpensePage'
import MLInsightsPage from './pages/MLInsightsPage'
import AnalyticsDashboard from './pages/AnalyticsDashboard'

// Temporary home page for Phase 1
function HomePage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl shadow-2xl p-8 max-w-2xl w-full">
        <div className="text-center">
          <div className="flex justify-center mb-6">
            <div className="bg-blue-600 text-white p-4 rounded-full">
              <svg className="w-12 h-12" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
          </div>
          
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            FinCore Analytics
          </h1>
          
          <p className="text-xl text-blue-600 font-semibold mb-6">
            AI-Based Personal Finance Advisor
          </p>
          
          <div className="bg-green-50 border border-green-200 rounded-lg p-4 mb-6">
            <div className="flex items-center justify-center">
              <svg className="w-6 h-6 text-green-600 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <span className="text-green-800 font-semibold">Phase 4 Complete: Expense Prediction</span>
            </div>
          </div>
          
          <div className="text-left bg-gray-50 rounded-lg p-6 mb-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Current Status:</h2>
            <ul className="space-y-2 text-gray-700">
              <li className="flex items-center">
                <span className="text-green-500 mr-2">✓</span>
                Backend Flask server running
              </li>
              <li className="flex items-center">
                <span className="text-green-500 mr-2">✓</span>
                MongoDB connection established
              </li>
              <li className="flex items-center">
                <span className="text-green-500 mr-2">✓</span>
                Income & Expense APIs ready
              </li>
              <li className="flex items-center">
                <span className="text-green-500 mr-2">✓</span>
                Transaction management UI complete
              </li>
              <li className="flex items-center">
                <span className="text-green-500 mr-2">✓</span>
                ML categorization model trained
              </li>
              <li className="flex items-center">
                <span className="text-green-500 mr-2">✓</span>
                ML Insights Dashboard deployed
              </li>
              <li className="flex items-center">
                <span className="text-green-500 mr-2">✓</span>
                Expense Prediction Analytics ready
              </li>
            </ul>
          </div>
          
          <div className="grid grid-cols-2 gap-4 mb-6">
            <a
              href="/income"
              className="bg-gradient-to-r from-green-500 to-green-600 text-white p-4 rounded-lg hover:shadow-lg transition-shadow duration-200"
            >
              <div className="text-3xl mb-2">💰</div>
              <div className="font-semibold">Income Manager</div>
              <div className="text-sm text-green-100">Track your income</div>
            </a>
            <a
              href="/expenses"
              className="bg-gradient-to-r from-red-500 to-red-600 text-white p-4 rounded-lg hover:shadow-lg transition-shadow duration-200"
            >
              <div className="text-3xl mb-2">💳</div>
              <div className="font-semibold">Expense Manager</div>
              <div className="text-sm text-red-100">Track your expenses</div>
            </a>
            <a
              href="/ml-insights"
              className="bg-gradient-to-r from-purple-500 to-indigo-600 text-white p-4 rounded-lg hover:shadow-lg transition-shadow duration-200"
            >
              <div className="text-3xl mb-2">🤖</div>
              <div className="font-semibold">ML Insights</div>
              <div className="text-sm text-purple-100">Predict categories</div>
            </a>
            <a
              href="/analytics"
              className="bg-gradient-to-r from-blue-500 to-cyan-600 text-white p-4 rounded-lg hover:shadow-lg transition-shadow duration-200"
            >
              <div className="text-3xl mb-2">📊</div>
              <div className="font-semibold">Analytics</div>
              <div className="text-sm text-blue-100">Expense predictions</div>
            </a>
          </div>
          
          <div className="text-sm text-gray-600 space-y-2">
            <p className="font-semibold">Coming Soon:</p>
            <div className="grid grid-cols-2 gap-2 text-left">
              <div className="bg-white p-3 rounded border text-gray-400">
                <span className="text-orange-600">🔔</span> Smart Alerts
              </div>
              <div className="bg-white p-3 rounded border text-gray-400">
                <span className="text-blue-600">📈</span> Reports
              </div>
            </div>
          </div>
          
          <p className="mt-6 text-gray-500 text-sm">
            College Final Year Project | AI & ML Integration
          </p>
        </div>
      </div>
    </div>
  )
}

function App() {
  return (
    <AppProvider>
      <Router>
        <div className="app">
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/income" element={<IncomePage />} />
            <Route path="/expenses" element={<ExpensePage />} />
            <Route path="/ml-insights" element={<MLInsightsPage />} />
            <Route path="/analytics" element={<AnalyticsDashboard />} />
            {/* Future routes:
            <Route path="/reports" element={<Reports />} />
            <Route path="/settings" element={<Settings />} />
            */}
          </Routes>
        </div>
      </Router>
    </AppProvider>
  )
}

export default App
