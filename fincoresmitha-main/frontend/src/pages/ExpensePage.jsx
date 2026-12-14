/**
 * Expense Management Page
 */

import { useState, useEffect } from 'react';
import { createExpense, getAllExpenses } from '../api/expenseApi';
import ExpenseForm from '../components/expense/ExpenseForm';
import ExpenseList from '../components/expense/ExpenseList';
import Card from '../components/common/Card';
import Alert from '../components/common/Alert';
import Button from '../components/common/Button';

const ExpensePage = () => {
  const [expenseList, setExpenseList] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [alert, setAlert] = useState({ type: '', message: '' });
  
  useEffect(() => {
    fetchExpenses();
  }, []);
  
  const fetchExpenses = async () => {
    try {
      setLoading(true);
      const response = await getAllExpenses();
      setExpenseList(response.data || []);
    } catch (error) {
      showAlert('error', error.message || 'Failed to load expense records');
    } finally {
      setLoading(false);
    }
  };
  
  const handleCreateExpense = async (expenseData) => {
    try {
      const response = await createExpense(expenseData);
      setExpenseList(prev => [response.data, ...prev]);
      setShowForm(false);
      showAlert('success', 'Expense added successfully!');
      
      // Refresh the list to ensure proper sorting
      setTimeout(fetchExpenses, 500);
    } catch (error) {
      showAlert('error', error.message || 'Failed to add expense');
      throw error;
    }
  };
  
  const showAlert = (type, message) => {
    setAlert({ type, message });
    setTimeout(() => setAlert({ type: '', message: '' }), 5000);
  };
  
  const totalExpenses = expenseList.reduce((sum, item) => sum + item.amount, 0);
  
  return (
    <div className="min-h-screen bg-gradient-to-br from-red-50 to-purple-50 p-4 md:p-8">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Expense Management</h1>
          <p className="text-gray-600">Track and manage your expense transactions</p>
        </div>
        
        {/* Alert */}
        {alert.message && (
          <Alert type={alert.type} message={alert.message} onClose={() => setAlert({ type: '', message: '' })} />
        )}
        
        {/* Summary Card */}
        <Card className="mb-6 bg-gradient-to-r from-red-500 to-red-600 text-white">
          <div className="flex justify-between items-center">
            <div>
              <p className="text-red-100 text-sm font-medium">Total Expenses</p>
              <p className="text-3xl font-bold mt-1">
                {new Intl.NumberFormat('en-IN', {
                  style: 'currency',
                  currency: 'INR'
                }).format(totalExpenses)}
              </p>
              <p className="text-red-100 text-sm mt-1">{expenseList.length} transaction{expenseList.length !== 1 ? 's' : ''}</p>
            </div>
            <div className="text-6xl opacity-20">💳</div>
          </div>
        </Card>
        
        {/* Main Content */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Form Section */}
          <div className="lg:col-span-1">
            <Card title={showForm ? "Add New Expense" : "Quick Actions"}>
              {!showForm ? (
                <div>
                  <Button
                    variant="danger"
                    onClick={() => setShowForm(true)}
                    className="w-full"
                  >
                    + Add Expense
                  </Button>
                  <div className="mt-4 p-3 bg-blue-50 rounded-lg">
                    <p className="text-sm text-blue-800">
                      💡 <strong>Tip:</strong> Record all expenses to maintain an accurate budget and identify spending patterns.
                    </p>
                  </div>
                </div>
              ) : (
                <ExpenseForm
                  onSubmit={handleCreateExpense}
                  onCancel={() => setShowForm(false)}
                />
              )}
            </Card>
          </div>
          
          {/* List Section */}
          <div className="lg:col-span-2">
            <Card title="Expense History">
              <ExpenseList expenses={expenseList} loading={loading} />
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ExpensePage;
