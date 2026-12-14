/**
 * Frontend ML Integration Test Script
 * Tests all ML API integrations from the frontend perspective
 */

import axios from 'axios';

const BASE_URL = 'http://localhost:5000/api';

// ANSI color codes
const GREEN = '\x1b[32m';
const RED = '\x1b[31m';
const YELLOW = '\x1b[33m';
const BLUE = '\x1b[34m';
const RESET = '\x1b[0m';

function log(message, color = RESET) {
  console.log(`${color}${message}${RESET}`);
}

function logSection(title) {
  console.log(`\n${'='.repeat(80)}`);
  log(title, BLUE);
  console.log(`${'='.repeat(80)}\n`);
}

function logTest(testName, passed, details = '') {
  const status = passed ? `${GREEN}✓ PASS${RESET}` : `${RED}✗ FAIL${RESET}`;
  console.log(`${status} - ${testName}`);
  if (details) {
    console.log(`    ${details}`);
  }
}

async function testModelStatus() {
  logSection('1. Test GET /api/ml/categorizer/status');
  
  try {
    const response = await axios.get(`${BASE_URL}/ml/categorizer/status`);
    
    if (response.status === 200) {
      const data = response.data.data;
      logTest('Model status endpoint', true, `Status: ${data.is_trained ? 'Trained' : 'Not Trained'}`);
      
      if (data.is_trained) {
        console.log(`    Algorithm: ${data.algorithm}`);
        console.log(`    Test Accuracy: ${(data.test_accuracy * 100).toFixed(2)}%`);
        console.log(`    Categories: ${data.categories.length}`);
      }
      
      return { passed: true, isTrained: data.is_trained };
    } else {
      logTest('Model status endpoint', false, `Unexpected status: ${response.status}`);
      return { passed: false, isTrained: false };
    }
  } catch (error) {
    logTest('Model status endpoint', false, error.message);
    return { passed: false, isTrained: false };
  }
}

async function testPredictCategory() {
  logSection('2. Test POST /api/ml/predict-category');
  
  const testCases = [
    'Lunch at McDonald\'s',
    'Uber ride to downtown',
    'Electric bill payment',
    'Movie tickets for two'
  ];
  
  let allPassed = true;
  
  for (const description of testCases) {
    try {
      const response = await axios.post(`${BASE_URL}/ml/predict-category`, {
        description: description
      });
      
      if (response.status === 200) {
        const data = response.data.data;
        logTest(
          `Predict: "${description.substring(0, 30)}..."`, 
          true, 
          `→ ${data.predicted_category} (${(data.confidence * 100).toFixed(2)}%)`
        );
      } else {
        logTest(`Predict: "${description}"`, false, `Status: ${response.status}`);
        allPassed = false;
      }
    } catch (error) {
      if (error.response && error.response.status === 404) {
        logTest(`Predict: "${description}"`, false, 'Model not trained');
      } else {
        logTest(`Predict: "${description}"`, false, error.message);
      }
      allPassed = false;
    }
  }
  
  return allPassed;
}

async function testInvalidPredictions() {
  logSection('3. Test Invalid Prediction Inputs');
  
  const testCases = [
    { payload: {}, expectedStatus: 400, name: 'Missing description' },
    { payload: { description: '' }, expectedStatus: 400, name: 'Empty description' },
    { payload: { description: '   ' }, expectedStatus: 400, name: 'Whitespace only' }
  ];
  
  let allPassed = true;
  
  for (const test of testCases) {
    try {
      const response = await axios.post(`${BASE_URL}/ml/predict-category`, test.payload);
      logTest(test.name, false, `Expected ${test.expectedStatus}, got ${response.status}`);
      allPassed = false;
    } catch (error) {
      if (error.response && error.response.status === test.expectedStatus) {
        logTest(test.name, true, `Correctly rejected with ${test.expectedStatus}`);
      } else {
        logTest(test.name, false, `Unexpected error: ${error.message}`);
        allPassed = false;
      }
    }
  }
  
  return allPassed;
}

async function testExistingAPIs() {
  logSection('4. Regression Test - Existing APIs');
  
  let allPassed = true;
  
  // Test income API
  try {
    const response = await axios.get(`${BASE_URL}/income`);
    if (response.status === 200) {
      logTest('GET /api/income', true, 'Income API working');
    } else {
      logTest('GET /api/income', false, `Status: ${response.status}`);
      allPassed = false;
    }
  } catch (error) {
    logTest('GET /api/income', false, error.message);
    allPassed = false;
  }
  
  // Test expense API
  try {
    const response = await axios.get(`${BASE_URL}/expenses`);
    if (response.status === 200) {
      logTest('GET /api/expenses', true, 'Expense API working');
    } else {
      logTest('GET /api/expenses', false, `Status: ${response.status}`);
      allPassed = false;
    }
  } catch (error) {
    logTest('GET /api/expenses', false, error.message);
    allPassed = false;
  }
  
  return allPassed;
}

async function main() {
  log('\n' + '='.repeat(80), BLUE);
  log('ML FRONTEND INTEGRATION TEST SUITE', BLUE);
  log('='.repeat(80) + '\n', BLUE);
  log(`Time: ${new Date().toLocaleString()}`);
  log(`Backend: ${BASE_URL}\n`);
  
  let allTestsPassed = true;
  
  // Test 1: Model status
  const statusResult = await testModelStatus();
  allTestsPassed = allTestsPassed && statusResult.passed;
  
  // Test 2: Category prediction (only if model is trained)
  if (statusResult.isTrained) {
    const predictResult = await testPredictCategory();
    allTestsPassed = allTestsPassed && predictResult;
  } else {
    log(`\n${YELLOW}Skipping prediction tests - model not trained${RESET}\n`);
  }
  
  // Test 3: Invalid predictions
  const invalidResult = await testInvalidPredictions();
  allTestsPassed = allTestsPassed && invalidResult;
  
  // Test 4: Regression
  const regressionResult = await testExistingAPIs();
  allTestsPassed = allTestsPassed && regressionResult;
  
  // Summary
  logSection('TEST SUMMARY');
  
  if (allTestsPassed) {
    log('='.repeat(80), GREEN);
    log('ALL TESTS PASSED ✓', GREEN);
    log('='.repeat(80) + '\n', GREEN);
    process.exit(0);
  } else {
    log('='.repeat(80), RED);
    log('SOME TESTS FAILED ✗', RED);
    log('='.repeat(80) + '\n', RED);
    process.exit(1);
  }
}

main().catch(error => {
  log(`\nFatal error: ${error.message}`, RED);
  process.exit(1);
});
