# Demo Expense Data - Usage Guide

## Overview

This guide explains how to use the demo expense data seeding scripts to test the **Phase 4 Expense Prediction** feature in FinCore Analytics.

## What Are Demo Expenses?

Demo expenses are realistic expense records generated for testing purposes. They allow you to:

- Test the expense prediction model without using real financial data
- Demonstrate the analytics dashboard features
- Verify the prediction engine works correctly
- Learn how the system behaves with different data patterns

**Important**: All demo records are clearly marked with the prefix `DEMO -` in their titles, making them easily distinguishable from genuine user expenses.

## Demo Data Specifications

### Time Period
- **Months**: September, October, November 2026
- **Records per month**: 10-15 expenses
- **Total records**: Approximately 35-40 expenses

### Categories
The demo data includes varied expenses across 6 categories:
- **Food**: Restaurant meals, groceries, coffee shops (₹100 - ₹1,200)
- **Transport**: Fuel, bus fare, taxi rides (₹50 - ₹800)
- **Shopping**: Clothing, electronics, online purchases (₹500 - ₹5,000)
- **Bills**: Electricity, internet, mobile recharge (₹500 - ₹3,000)
- **Healthcare**: Doctor visits, medicines, medical tests (₹200 - ₹2,500)
- **Entertainment**: Movies, concerts, streaming services (₹200 - ₹1,500)

### Data Characteristics
- Realistic amount ranges per category
- Random distribution throughout each month
- Proper MongoDB schema compliance
- Matching existing expense record structure

## Prerequisites

Before running the scripts, ensure:

1. **MongoDB is running** and accessible
2. **Backend virtual environment is set up**
3. **Dependencies are installed** (`pymongo`, etc.)
4. **Database connection is configured** (check `.env` file)

## Script 1: Seed Demo Expenses

### Purpose
Inserts demo expense records into the MongoDB `expenses` collection.

### Location
```
backend/seed_demo_expenses.py
```

### Usage

#### Step 1: Navigate to backend directory
```bash
cd fincoresmitha-main/backend
```

#### Step 2: Activate virtual environment
**Windows (PowerShell)**:
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt)**:
```cmd
venv\Scripts\activate.bat
```

**Linux/Mac**:
```bash
source venv/bin/activate
```

#### Step 3: Run the seed script
```bash
python seed_demo_expenses.py
```

### Interactive Prompts

The script will:

1. **Check for existing demo data**
   - If demo records already exist, it will warn you
   - You can choose to add more or cancel

2. **Display a summary**
   - Shows date range, total records, monthly breakdown
   - Shows category distribution and statistics

3. **Ask for confirmation**
   - Type `yes` or `y` to proceed
   - Type `no` or `n` to cancel

### Example Output

```
======================================================================
FINCORE ANALYTICS - DEMO EXPENSE SEEDER
======================================================================

🔍 Searching for existing demo records...
✅ No existing demo records found. Database is clean.

======================================================================
DEMO EXPENSE DATA SUMMARY
======================================================================

Date Range: 2026-09-02 to 2026-11-29
Total Records: 38

Expenses by Month:
  September 2026 : 15 expenses, ₹21,138.36 total
  October 2026   : 10 expenses, ₹15,940.00 total
  November 2026  : 13 expenses, ₹11,120.53 total

Expenses by Category:
  Food           :  9 expenses, ₹6,522.25 total, ₹724.69 avg
  Transport      :  6 expenses, ₹2,307.90 total, ₹384.65 avg
  Shopping       :  8 expenses, ₹24,936.59 total, ₹3,117.07 avg
  Bills          :  2 expenses, ₹2,679.97 total, ₹1,339.98 avg
  Healthcare     :  6 expenses, ₹5,755.54 total, ₹959.26 avg
  Entertainment  :  7 expenses, ₹5,996.64 total, ₹856.66 avg

Overall Statistics:
  Total Amount: ₹48,198.89
  Average per Expense: ₹1,268.39

======================================================================

📝 Ready to insert demo expense records into MongoDB.
   Collection: expenses
   Identifier: All titles start with 'DEMO -'

Proceed with insertion? (yes/no): yes

✅ Success! Inserted 38 demo expense records.

Next Steps:
1. Start the Flask backend server
2. Open the Analytics Dashboard (http://localhost:5173/analytics)
3. Click 'Train Prediction Model' button
4. View expense predictions for different forecast horizons
5. When done testing, run: python remove_demo_expenses.py
```

### Safety Features

- **Duplicate prevention**: Warns if demo data already exists
- **Confirmation required**: Won't insert without explicit user approval
- **Clear identification**: All demo records have `DEMO -` prefix
- **Non-destructive**: Does not modify or delete existing expenses

## Script 2: Remove Demo Expenses

### Purpose
Removes ONLY demo expense records from the database, leaving genuine user expenses untouched.

### Location
```
backend/remove_demo_expenses.py
```

### Usage

#### Step 1-2: Same as above (navigate and activate venv)

#### Step 3: Run the cleanup script
```bash
python remove_demo_expenses.py
```

### Interactive Process

The script will:

1. **Search for demo records**
   - Finds all records with `DEMO -` prefix
   - If none found, exits gracefully

2. **Display summary**
   - Shows what will be deleted
   - Shows sample records

3. **Perform safety check**
   - Counts genuine (non-demo) expenses
   - Confirms they won't be affected

4. **Ask for confirmation**
   - Type `yes` or `y` to delete
   - Type `no` or `n` to cancel

### Example Output

```
======================================================================
FINCORE ANALYTICS - DEMO EXPENSE CLEANUP
======================================================================

🔍 Searching for demo expense records...

======================================================================
DEMO EXPENSE RECORDS FOUND
======================================================================

Total Demo Records: 38
Date Range: 2026-09-02 to 2026-11-29

Demo Expenses by Month:
  September 2026 : 15 expenses, ₹21,138.36 total
  October 2026   : 10 expenses, ₹15,940.00 total
  November 2026  : 13 expenses, ₹11,120.53 total

Sample Demo Records (first 5):
  1. 2026-09-02 | Food         | ₹  724.69 | DEMO - Restaurant dinner
  2. 2026-09-05 | Transport    | ₹  384.65 | DEMO - Fuel station
  3. 2026-09-08 | Shopping     | ₹3,117.07 | DEMO - Clothing store
  ... and 33 more records

======================================================================

✅ Safety Check: Found 25 genuine (non-demo) expense records.
   These will NOT be affected by the cleanup.

⚠️  WARNING: This will permanently delete 38 demo expense records.
   Only records with titles starting with 'DEMO -' will be removed.
   Your genuine expense records will remain untouched.

Proceed with deletion? (yes/no): yes

✅ Success! Deleted 38 demo expense records.
✅ Verified: All 25 genuine expense records are intact.

Demo data cleanup complete!
```

### Safety Features

- **Selective deletion**: Only removes records with `DEMO -` prefix
- **Safety check**: Verifies genuine expenses are protected
- **Confirmation required**: Won't delete without explicit approval
- **Verification**: Confirms genuine records remain after cleanup

## Testing the Expense Prediction Feature

### Complete Workflow

#### 1. Seed Demo Data
```bash
python seed_demo_expenses.py
```
- Confirm insertion when prompted

#### 2. Start Backend Server
In a new terminal:
```bash
cd fincoresmitha-main/backend
.\venv\Scripts\Activate.ps1  # Windows
python app.py
```
- Backend should start on `http://localhost:5000`

#### 3. Start Frontend Development Server
In another terminal:
```bash
cd fincoresmitha-main/frontend
npm run dev
```
- Frontend should start on `http://localhost:5173`

#### 4. Access Analytics Dashboard
- Open browser: `http://localhost:5173/analytics`
- You should see the Expense Prediction Dashboard

#### 5. Check Data Availability
The dashboard should show:
- ✅ "Historical data available (3 months)"
- ✅ Monthly spending trends chart visible
- ✅ "Train Prediction Model" button enabled

#### 6. Train the Model
- Click **"Train Prediction Model"** button
- Wait for training to complete (5-10 seconds)
- Model metrics should appear (MAE, RMSE, R²)

#### 7. View Predictions
- Select forecast horizon: **1 month**, **3 months**, **6 months**, or **12 months**
- Click **"Get Predictions"** button
- View predicted expense amounts with confidence intervals
- See combined historical + predicted chart

#### 8. Test Different Horizons
- Try all forecast horizons (1, 3, 6, 12 months)
- Observe how predictions change
- Note the confidence intervals widen for longer horizons

#### 9. Review Metrics
Check the model performance metrics:
- **MAE** (Mean Absolute Error): Lower is better
- **RMSE** (Root Mean Squared Error): Lower is better
- **R²** (R-squared): Higher is better (0-1 scale)

#### 10. Cleanup Demo Data
When testing is complete:
```bash
python remove_demo_expenses.py
```
- Confirm deletion when prompted

## Verification After Cleanup

After removing demo data:

1. **Refresh Analytics Dashboard**
   - Should show "No historical expense data" message
   - Train button should be disabled

2. **Check Expenses Page**
   - Navigate to `http://localhost:5173/expenses`
   - Verify no demo records are visible
   - Genuine expenses (if any) should remain

3. **Verify Database**
   - Run: `python -c "from utils.db_connection import get_collection; c = get_collection('expenses'); print(f'Demo records: {c.count_documents({\"title\": {\"$regex\": \"^DEMO -\"}})}')" `
   - Should output: `Demo records: 0`

## Troubleshooting

### "MongoDB connection failed"
**Solution**: Ensure MongoDB is running and connection string in `.env` is correct.

### "Model training failed: Insufficient data"
**Solution**: Ensure demo data was successfully inserted. Run `seed_demo_expenses.py` again.

### "Module not found" errors
**Solution**: Activate virtual environment and ensure dependencies are installed:
```bash
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Demo data already exists warning
**Solution**: Run `remove_demo_expenses.py` first, then run `seed_demo_expenses.py` again.

### Cannot train model after seeding
**Possible causes**:
1. Backend server not running
2. API endpoints not registered
3. MongoDB connection lost
4. Demo data not properly inserted

**Solution**: Check backend logs, verify MongoDB connection, restart servers.

## Important Notes

### Data Sufficiency Requirements

The prediction model requires:
- **Minimum**: 3 months of historical data
- **Recommended**: 6+ months for better accuracy
- **Demo data**: Provides exactly 3 months (minimum requirement)

### Prediction Accuracy

Demo data predictions:
- ✅ Will work (meets minimum requirements)
- ⚠️ May have lower accuracy (only 3 months)
- 📊 R² score may be moderate (0.5-0.7 typical)

For production use, accumulate more historical data for better predictions.

### Model Retraining

If you:
- Add more demo data (don't remove first)
- Mix demo with real data
- Extend the time period

You MUST retrain the model from the dashboard to include new data.

### Database Safety

The scripts are designed to be safe:
- ✅ Demo records clearly marked with `DEMO -` prefix
- ✅ Cleanup only removes demo records (regex match on title)
- ✅ Genuine user expenses are never touched
- ✅ Confirmation required before any database modification

However, always:
- 🔒 Backup your database before testing
- 🔍 Review summaries before confirming operations
- 🧪 Test on a development database first

## Additional Commands

### Test Script (No Database Insertion)
```bash
python test_demo_scripts.py
```
- Validates demo generation logic
- Tests data structure
- Shows statistics
- Does NOT insert into database

### Manual Verification
Check how many demo records exist:
```bash
python -c "from utils.db_connection import get_collection; c = get_collection('expenses'); count = c.count_documents({'title': {'\$regex': '^DEMO -'}}); print(f'Demo records in database: {count}')"
```

Check total expenses:
```bash
python -c "from utils.db_connection import get_collection; c = get_collection('expenses'); print(f'Total expenses: {c.count_documents({})}')"
```

## Support

For issues or questions:
1. Check troubleshooting section above
2. Review backend logs (`backend/logs/`)
3. Verify MongoDB connection
4. Ensure all dependencies are installed
5. Check Flask and frontend console for errors

---

**Last Updated**: Phase 4.3 - Frontend Integration  
**Version**: 1.0  
**Status**: Production Ready
