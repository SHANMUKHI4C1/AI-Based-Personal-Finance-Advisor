/**
 * Model Status Display Component
 * Shows comprehensive information about the ML model status and metadata
 */

import { useState, useEffect } from 'react';
import Card from '../common/Card';

const ModelStatusDisplay = ({ status, loading, onRefresh }) => {
  if (loading) {
    return (
      <Card title="Model Status">
        <div className="flex items-center justify-center py-8">
          <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-blue-600"></div>
        </div>
      </Card>
    );
  }

  if (!status) {
    return (
      <Card title="Model Status">
        <div className="text-center py-8 text-gray-500">
          <p>Unable to load model status</p>
        </div>
      </Card>
    );
  }

  const isModelTrained = status.is_trained;

  return (
    <Card title="Model Status" className="h-full">
      <div className="space-y-4">
        {/* Training Status Badge */}
        <div className="flex items-center justify-between">
          <span className="text-sm font-medium text-gray-700">Status</span>
          <span className={`px-3 py-1 rounded-full text-sm font-medium ${
            isModelTrained 
              ? 'bg-green-100 text-green-800' 
              : 'bg-yellow-100 text-yellow-800'
          }`}>
            {isModelTrained ? '✓ Trained' : '⚠ Not Trained'}
          </span>
        </div>

        {isModelTrained ? (
          <>
            {/* Model Information */}
            <div className="border-t pt-4 space-y-3">
              <InfoRow label="Algorithm" value={status.algorithm || 'N/A'} />
              <InfoRow label="Version" value={status.version || 'N/A'} />
              
              {status.trained_at && (
                <InfoRow 
                  label="Trained At" 
                  value={new Date(status.trained_at).toLocaleString('en-US', {
                    year: 'numeric',
                    month: 'short',
                    day: 'numeric',
                    hour: '2-digit',
                    minute: '2-digit'
                  })} 
                />
              )}
            </div>

            {/* Accuracy Metrics */}
            {(status.train_accuracy !== undefined || status.test_accuracy !== undefined) && (
              <div className="border-t pt-4 space-y-3">
                <h3 className="text-sm font-semibold text-gray-900">Accuracy Metrics</h3>
                
                {status.train_accuracy !== undefined && (
                  <div>
                    <div className="flex justify-between text-sm mb-1">
                      <span className="text-gray-600">Training Accuracy</span>
                      <span className="font-medium text-gray-900">
                        {(status.train_accuracy * 100).toFixed(2)}%
                      </span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div 
                        className="bg-blue-600 h-2 rounded-full transition-all duration-500"
                        style={{ width: `${status.train_accuracy * 100}%` }}
                      ></div>
                    </div>
                  </div>
                )}

                {status.test_accuracy !== undefined && (
                  <div>
                    <div className="flex justify-between text-sm mb-1">
                      <span className="text-gray-600">Testing Accuracy</span>
                      <span className="font-medium text-gray-900">
                        {(status.test_accuracy * 100).toFixed(2)}%
                      </span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div 
                        className="bg-green-600 h-2 rounded-full transition-all duration-500"
                        style={{ width: `${status.test_accuracy * 100}%` }}
                      ></div>
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Dataset Information */}
            {(status.training_records || status.testing_records) && (
              <div className="border-t pt-4 space-y-3">
                <h3 className="text-sm font-semibold text-gray-900">Dataset</h3>
                {status.training_records && (
                  <InfoRow label="Training Records" value={status.training_records} />
                )}
                {status.testing_records && (
                  <InfoRow label="Testing Records" value={status.testing_records} />
                )}
                {status.total_records && (
                  <InfoRow label="Total Records" value={status.total_records} />
                )}
                {status.vocabulary_size && (
                  <InfoRow label="Vocabulary Size" value={status.vocabulary_size} />
                )}
              </div>
            )}

            {/* Categories */}
            {status.categories && status.categories.length > 0 && (
              <div className="border-t pt-4">
                <h3 className="text-sm font-semibold text-gray-900 mb-3">
                  Supported Categories ({status.categories.length})
                </h3>
                <div className="flex flex-wrap gap-2">
                  {status.categories.map((category, index) => (
                    <span 
                      key={index}
                      className="px-3 py-1 bg-blue-50 text-blue-700 rounded-full text-sm font-medium"
                    >
                      {category}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* MongoDB Status */}
            {status.mongodb_stored !== undefined && (
              <div className="border-t pt-4">
                <InfoRow 
                  label="MongoDB Storage" 
                  value={status.mongodb_stored ? 'Connected ✓' : 'Not Connected'} 
                />
              </div>
            )}
          </>
        ) : (
          <div className="border-t pt-4">
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
              <p className="text-sm text-yellow-800">
                {status.message || 'The model has not been trained yet. Please train the model to start using predictions.'}
              </p>
            </div>
          </div>
        )}

        {/* Refresh Button */}
        {onRefresh && (
          <div className="border-t pt-4">
            <button
              onClick={onRefresh}
              className="w-full px-4 py-2 text-sm font-medium text-blue-600 bg-blue-50 rounded-lg hover:bg-blue-100 transition-colors"
            >
              🔄 Refresh Status
            </button>
          </div>
        )}
      </div>
    </Card>
  );
};

// Helper component for info rows
const InfoRow = ({ label, value }) => (
  <div className="flex justify-between items-center">
    <span className="text-sm text-gray-600">{label}</span>
    <span className="text-sm font-medium text-gray-900">{value}</span>
  </div>
);

export default ModelStatusDisplay;
