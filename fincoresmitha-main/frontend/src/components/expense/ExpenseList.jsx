/**
 * Expense List Component
 */

import LoadingSpinner from '../common/LoadingSpinner';

const ExpenseList = ({ expenses, loading }) => {
  if (loading) {
    return (
      <div className="py-8">
        <LoadingSpinner size="lg" />
        <p className="text-center text-gray-600 mt-4">Loading expense records...</p>
      </div>
    );
  }
  
  if (!expenses || expenses.length === 0) {
    return (
      <div className="text-center py-8">
        <svg className="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 10h18M7 15h1m4 0h1m-7 4h12a3 3 0 003-3V8a3 3 0 00-3-3H6a3 3 0 00-3 3v8a3 3 0 003 3z" />
        </svg>
        <h3 className="mt-2 text-sm font-medium text-gray-900">No expense records</h3>
        <p className="mt-1 text-sm text-gray-500">Get started by adding your first expense transaction.</p>
      </div>
    );
  }
  
  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { 
      year: 'numeric', 
      month: 'short', 
      day: 'numeric' 
    });
  };
  
  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      minimumFractionDigits: 2
    }).format(amount);
  };
  
  return (
    <div className="space-y-3">
      {expenses.map((item) => (
        <div
          key={item._id}
          className="bg-white border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow duration-200"
        >
          <div className="flex justify-between items-start">
            <div className="flex-1">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-semibold text-gray-900">{item.title}</h3>
                <span className="text-xl font-bold text-red-600">
                  {formatCurrency(item.amount)}
                </span>
              </div>
              
              <div className="mt-2 flex flex-wrap gap-2">
                <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-purple-100 text-purple-800">
                  {item.category}
                </span>
                <span className="text-sm text-gray-500">
                  {formatDate(item.date)}
                </span>
                {item.is_anomaly && (
                  <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">
                    ⚠ Anomaly
                  </span>
                )}
              </div>
              
              {item.description && (
                <p className="mt-2 text-sm text-gray-600">{item.description}</p>
              )}
            </div>
          </div>
        </div>
      ))}
    </div>
  );
};

export default ExpenseList;
