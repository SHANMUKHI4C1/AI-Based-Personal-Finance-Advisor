/**
 * Income Management Page
 */

import { useState, useEffect } from 'react';
import { createIncome, getAllIncome } from '../api/incomeApi';
import IncomeForm from '../components/income/IncomeForm';
import IncomeList from '../components/income/IncomeList';
import Card from '../components/common/Card';
import Alert from '../components/common/Alert';
import Button from '../components/common/Button';

const IncomePage = () => {
  const [incomeList, setIncomeList] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [alert, setAlert] = useState({ type: '', message: '' });
  
  useEffect(() => {
    fetchIncome();
  }, []);
  
  const fetchIncome = async () => {
    try {
      setLoading(true);
      const response = await getAllIncome();
      setIncomeList(response.data || []);
    } catch (error) {
      showAlert('error', error.message || 'Failed to load income records');
    } finally {
      setLoading(false);
    }
  };
  
  const handleCreateIncome = async (incomeData) => {
    try {
      const response = await createIncome(incomeData);
      setIncomeList(prev => [response.data, ...prev]);
      setShowForm(false);
      showAlert('success', 'Income added successfully!');
      
      // Refresh the list to ensure proper sorting
      setTimeout(fetchIncome, 500);
    } catch (error) {
      showAlert('error', error.message || 'Failed to add income');
      throw error;
    }
  };
  
  const showAlert = (type, message) => {
    setAlert({ type, message });
    setTimeout(() => setAlert({ type: '', message: '' }), 5000);
  };
  
  const totalIncome = incomeList.reduce((sum, item) => sum + item.amount, 0);
  
  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-blue-50 p-4 md:p-8">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Income Management</h1>
          <p className="text-gray-600">Track and manage your income transactions</p>
        </div>
        
        {/* Alert */}
        {alert.message && (
          <Alert type={alert.type} message={alert.message} onClose={() => setAlert({ type: '', message: '' })} />
        )}
        
        {/* Summary Card */}
        <Card className="mb-6 bg-gradient-to-r from-green-500 to-green-600 text-white">
          <div className="flex justify-between items-center">
            <div>
              <p className="text-green-100 text-sm font-medium">Total Income</p>
              <p className="text-3xl font-bold mt-1">
                {new Intl.NumberFormat('en-IN', {
                  style: 'currency',
                  currency: 'INR'
                }).format(totalIncome)}
              </p>
              <p className="text-green-100 text-sm mt-1">{incomeList.length} transaction{incomeList.length !== 1 ? 's' : ''}</p>
            </div>
            <div className="text-6xl opacity-20">💰</div>
          </div>
        </Card>
        
        {/* Main Content */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Form Section */}
          <div className="lg:col-span-1">
            <Card title={showForm ? "Add New Income" : "Quick Actions"}>
              {!showForm ? (
                <div>
                  <Button
                    variant="success"
                    onClick={() => setShowForm(true)}
                    className="w-full"
                  >
                    + Add Income
                  </Button>
                  <div className="mt-4 p-3 bg-blue-50 rounded-lg">
                    <p className="text-sm text-blue-800">
                      💡 <strong>Tip:</strong> Record all your income sources to get accurate financial insights.
                    </p>
                  </div>
                </div>
              ) : (
                <IncomeForm
                  onSubmit={handleCreateIncome}
                  onCancel={() => setShowForm(false)}
                />
              )}
            </Card>
          </div>
          
          {/* List Section */}
          <div className="lg:col-span-2">
            <Card title="Income History">
              <IncomeList income={incomeList} loading={loading} />
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
};

export default IncomePage;
