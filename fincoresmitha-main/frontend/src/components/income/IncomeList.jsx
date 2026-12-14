/**
 * Income List Component
 */

import LoadingSpinner from '../common/LoadingSpinner';

const IncomeList = ({ income, loading }) => {
  if (loading) {
    return (
      <div className="py-8">
        <LoadingSpinner size="lg" />
        <p className="text-center text-gray-600 mt-4">Loading income records...</p>
      </div>
    );
  }
  
  if (!income || income.length === 0) {
    return (
      <div className="text-center py-8">
        <svg className="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
        <h3 className="mt-2 text-sm font-medium text-gray-900">No income records</h3>
        <p className="mt-1 text-sm text-gray-500">Get started by adding your first income transaction.</p>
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
      {income.map((item) => (
        <div
          key={item._id}
          className="bg-white border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow duration-200"
        >
          <div className="flex justify-between items-start">
            <div className="flex-1">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-semibold text-gray-900">{item.title}</h3>
                <span className="text-xl font-bold text-green-600">
                  {formatCurrency(item.amount)}
                </span>
              </div>
              
              <div className="mt-2 flex flex-wrap gap-2">
                <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                  {item.category}
                </span>
                <span className="text-sm text-gray-500">
                  {formatDate(item.date)}
                </span>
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

export default IncomeList;
